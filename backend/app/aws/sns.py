import json
from typing import Any

import requests
from requests_aws4auth import AWS4Auth


class SNSClient:
    def __init__(
        self,
        region: str,
        topic_arn: str,
        auth: AWS4Auth,
    ):
        self.region = region
        self.topic_arn = topic_arn
        self.auth = auth
        self.endpoint = (
            f"https://sns.{region}.amazonaws.com/"
        )

    def publish_alert(
        self,
        alert: dict[str, Any],
    ) -> dict[str, Any]:
        response = requests.post(
            self.endpoint,
            auth=self.auth,
            data={
                "Action": "Publish",
                "Version": "2010-03-31",
                "TopicArn": self.topic_arn,
                "Message": json.dumps(alert),
                "Subject": "Smart Campus Alert",
            },
            timeout=15,
        )
        response.raise_for_status()
        return {
            "status": "published",
            "response": response.text,
        }
