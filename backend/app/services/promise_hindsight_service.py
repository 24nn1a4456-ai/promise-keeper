import os

from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

_client = None


def _get_hindsight_config():
    """Read Hindsight configuration from environment variables."""
    api_key = os.getenv("HINDSIGHT_API_KEY")
    base_url = os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.ai")
    bank_id = os.getenv("HINDSIGHT_BANK_ID", "promisekeeper-memory")

    if not api_key:
        raise ValueError("HINDSIGHT_API_KEY is missing in .env")

    return api_key, base_url, bank_id


def get_promise_hindsight_client() -> tuple[Hindsight, str]:
    """Lazily initialize and return the Hindsight client and shared bank ID."""
    global _client
    api_key, base_url, bank_id = _get_hindsight_config()

    if _client is None:
        _client = Hindsight(
            base_url=base_url,
            api_key=api_key
        )

    return _client, bank_id


def retain_promise_memory(content: str, customer_id: str, context: str = "Customer interaction"):
    """Store customer information in Hindsight using a customer-specific tag."""
    client, bank_id = get_promise_hindsight_client()
    return client.retain(
        bank_id=bank_id,
        content=content,
        context=context,
        tags=[f"customer:{customer_id}"]
    )


def recall_promise_memory(query: str, customer_id: str):
    """Retrieve Hindsight memories belonging strictly to a specific customer tag."""
    client, bank_id = get_promise_hindsight_client()
    return client.recall(
        bank_id=bank_id,
        query=query,
        tags=[f"customer:{customer_id}"],
        tags_match="all_strict"
    )


def reflect_promise_memory(query: str, customer_id: str):
    """Generate Hindsight reflection insights for a specific customer tag."""
    client, bank_id = get_promise_hindsight_client()
    return client.reflect(
        bank_id=bank_id,
        query=query,
        budget="low",
        tags=[f"customer:{customer_id}"],
        tags_match="all_strict"
    )


def close_promise_hindsight_client():
    """Close the lazy Hindsight client if it was initialized."""
    global _client
    if _client is not None:
        _client.close()
        _client = None
