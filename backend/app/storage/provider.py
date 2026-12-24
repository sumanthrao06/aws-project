from backend.app.config import settings
from backend.app.storage.local import LocalJsonStore
from backend.app.storage.dynamodb import DynamoDBStore


local_store = LocalJsonStore()


def get_storage_provider():
    if settings.AWS_ENABLED:
        return DynamoDBStore()

    return local_store


storage_provider = get_storage_provider()
