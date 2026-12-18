
import os
import re

from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

API_KEY = os.getenv("HINDSIGHT_API_KEY")
BASE_URL = os.getenv(
    "HINDSIGHT_BASE_URL",
    "https://api.hindsight.ai"
)

if not API_KEY:
    raise RuntimeError("HINDSIGHT_API_KEY is missing")

client = Hindsight(
    base_url=BASE_URL,
    api_key=API_KEY,
    timeout=30.0
)


def get_customer_bank_id(customer_id: int) -> str:
    if customer_id <= 0:
        raise ValueError("Invalid customer ID")

    return f"promisekeeper-customer-{customer_id}"


def retain_memory(
    customer_id: int,
    content: str,
    context: str = None
):
    bank_id = get_customer_bank_id(customer_id)

    return client.retain(
        bank_id=bank_id,
        content=content,
        context=context
    )


def recall_memory(customer_id: int, query: str):
    bank_id = get_customer_bank_id(customer_id)

    return client.recall(
        bank_id=bank_id,
        query=query,
        budget="low"
    )


def reflect_memory(customer_id: int, query: str):
    bank_id = get_customer_bank_id(customer_id)

    return client.reflect(
        bank_id=bank_id,
        query=query
    )


def close_hindsight_client():
    client.close()
