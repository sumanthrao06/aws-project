import configparser
import os
import threading
from datetime import datetime, timezone, timedelta
from pathlib import Path

import requests
from requests_aws4auth import AWS4Auth

_credentials_cache = None
_credentials_expiry = None
_credentials_lock = threading.Lock()


def _load_shared_credentials():
    creds_path = Path(
        os.getenv("AWS_SHARED_CREDENTIALS_FILE")
        or (Path.home() / ".aws" / "credentials")
    )
    if not creds_path.is_file():
        return None

    profile = os.getenv("AWS_PROFILE") or os.getenv("AWS_DEFAULT_PROFILE") or "default"
    parser = configparser.RawConfigParser()
    parser.read(creds_path, encoding="utf-8")

    section = profile if parser.has_section(profile) else ("default" if parser.has_section("default") else None)
    if not section:
        return None

    access_key = parser.get(section, "aws_access_key_id", fallback="").strip()
    secret_key = parser.get(section, "aws_secret_access_key", fallback="").strip()
    session_token = parser.get(section, "aws_session_token", fallback="").strip() or None

    if access_key and secret_key:
        return access_key, secret_key, session_token
    return None


def get_aws_credentials():
    global _credentials_cache, _credentials_expiry

    access_key = os.getenv("AWS_ACCESS_KEY_ID")
    secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    session_token = os.getenv("AWS_SESSION_TOKEN")

    if access_key and secret_key:
        return access_key, secret_key, session_token

    shared_creds = _load_shared_credentials()
    if shared_creds:
        return shared_creds

    with _credentials_lock:
        now = datetime.now(timezone.utc)

        if (
            _credentials_cache is not None
            and _credentials_expiry is not None
            and now < _credentials_expiry
        ):
            return _credentials_cache

        try:
            token_response = requests.put(
                "http://169.254.169.254/latest/api/token",
                headers={
                    "X-aws-ec2-metadata-token-ttl-seconds": "21600"
                },
                timeout=2,
            )
            token_response.raise_for_status()
            token = token_response.text

            headers = {"X-aws-ec2-metadata-token": token}

            role_response = requests.get(
                "http://169.254.169.254/latest/meta-data/iam/security-credentials/",
                headers=headers,
                timeout=2,
            )
            role_response.raise_for_status()
            role_name = role_response.text.strip()

            credentials_response = requests.get(
                "http://169.254.169.254/latest/meta-data/iam/security-credentials/"
                + role_name,
                headers=headers,
                timeout=2,
            )
            credentials_response.raise_for_status()
            credentials = credentials_response.json()

            if credentials.get("Code") != "Success":
                raise RuntimeError(
                    "Unable to retrieve EC2 role credentials"
                )

            result = (
                credentials["AccessKeyId"],
                credentials["SecretAccessKey"],
                credentials["Token"],
            )

            expiration = datetime.fromisoformat(
                credentials["Expiration"].replace("Z", "+00:00")
            )

            _credentials_cache = result
            _credentials_expiry = expiration - timedelta(minutes=5)

            return result

        except requests.RequestException as exc:
            raise RuntimeError(
                "AWS credentials unavailable. Configure AWS credentials "
                "locally or run on an EC2 instance with an IAM role."
            ) from exc


def create_aws_auth(region: str, service: str) -> AWS4Auth:
    access_key, secret_key, session_token = get_aws_credentials()

    return AWS4Auth(
        access_key,
        secret_key,
        region,
        service,
        session_token=session_token,
    )
