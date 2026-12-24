import requests
from typing import Any
from requests_aws4auth import AWS4Auth


class DynamoDBClient:
    def __init__(self, region: str, auth: AWS4Auth):
        self.region = region
        self.auth = auth
        self.endpoint = (
            f"https://dynamodb.{region}.amazonaws.com/"
        )

    def request(
        self,
        operation: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        response = requests.post(
            self.endpoint,
            auth=self.auth,
            headers={
                "Content-Type": "application/x-amz-json-1.0",
                "X-Amz-Target": f"DynamoDB_20120810.{operation}",
            },
            json=payload,
            timeout=20,
        )

        response.raise_for_status()
        return response.json()
