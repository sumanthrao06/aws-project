from __future__ import annotations
import json
import xml.etree.ElementTree as ET
from typing import Any

import requests
from requests_aws4auth import AWS4Auth

SQS_NS = {"sqs": "http://queue.amazonaws.com/doc/2012-11-05/"}


class SQSClient:
    def __init__(
        self,
        region: str,
        queue_url: str,
        auth: AWS4Auth,
    ):
        self.region = region
        self.queue_url = queue_url
        self.auth = auth
        self.endpoint = f"https://sqs.{region}.amazonaws.com/"

    def send_message(self, event: dict[str, Any]) -> dict[str, Any]:
        response = requests.post(
            self.queue_url,
            auth=self.auth,
            data={
                "Action": "SendMessage",
                "Version": "2012-11-05",
                "MessageBody": json.dumps(event, default=str),
            },
            timeout=15,
        )
        response.raise_for_status()
        return {"status": "sent", "response": response.text}

    def receive_messages(
        self,
        max_messages: int = 10,
        wait_time_seconds: int = 2,
        visibility_timeout: int | None = None,
    ) -> list[dict[str, Any]]:
        data: dict[str, Any] = {
            "Action": "ReceiveMessage",
            "Version": "2012-11-05",
            "MaxNumberOfMessages": str(max(1, min(max_messages, 10))),
            "WaitTimeSeconds": str(max(0, min(wait_time_seconds, 20))),
        }
        if visibility_timeout is not None:
            data["VisibilityTimeout"] = str(visibility_timeout)

        response = requests.post(
            self.queue_url,
            auth=self.auth,
            data=data,
            timeout=20,
        )
        response.raise_for_status()

        root = ET.fromstring(response.text)
        messages: list[dict[str, Any]] = []
        for msg in root.findall(".//sqs:Message", SQS_NS):
            body_raw = msg.findtext("sqs:Body", default="", namespaces=SQS_NS)
            try:
                body = json.loads(body_raw)
            except json.JSONDecodeError:
                body = body_raw
            messages.append(
                {
                    "messageId": msg.findtext("sqs:MessageId", default="", namespaces=SQS_NS),
                    "receiptHandle": msg.findtext("sqs:ReceiptHandle", default="", namespaces=SQS_NS),
                    "body": body,
                    "rawBody": body_raw,
                }
            )
        return messages

    def delete_message(self, receipt_handle: str) -> None:
        response = requests.post(
            self.queue_url,
            auth=self.auth,
            data={
                "Action": "DeleteMessage",
                "Version": "2012-11-05",
                "ReceiptHandle": receipt_handle,
            },
            timeout=15,
        )
        response.raise_for_status()
