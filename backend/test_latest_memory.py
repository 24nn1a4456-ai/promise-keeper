
from app.services.hindsight_service import (
    recall_memory,
    close_hindsight_client
)

try:
    result = recall_memory(
        customer_id=2,
        query="What was the customer's latest support conversation with PromiseKeeper AI?"
    )

    print("\nLATEST CUSTOMER MEMORIES")
    print("=" * 45)

    for item in result.results:
        print("\n", item.text)

finally:
    close_hindsight_client()
