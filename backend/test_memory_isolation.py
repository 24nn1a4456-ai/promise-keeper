
from app.services.hindsight_service import (
    recall_memory,
    close_hindsight_client
)

try:
    customers = {
        1: "Test customer 1 prefers email communication.",
        2: "Test customer 2 prefers phone communication."
    }

    for customer_id, expected_memory in customers.items():

        result = recall_memory(
            customer_id=customer_id,
            query="What is this customer's preferred communication method?"
        )

        memories = [
            item.text.lower()
            for item in result.results
        ]

        print(f"\nCUSTOMER {customer_id}")
        print("-" * 40)

        for memory in memories:
            print(memory)

        other_customer_id = 2 if customer_id == 1 else 1

        other_customer_memory = customers[other_customer_id].lower()

        if any(other_customer_memory in memory for memory in memories):
            print("ISOLATION TEST FAILED")
        else:
            print("NO EXACT TEST-MEMORY LEAK DETECTED")

finally:
    close_hindsight_client()
