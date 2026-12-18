
from app.services.hindsight_service import (
    client,
    get_customer_bank_id,
    retain_memory,
    recall_memory,
    close_hindsight_client
)

try:
    # Create isolated banks for both test customers.
    for customer_id in [1, 2]:
        bank_id = get_customer_bank_id(customer_id)

        client.create_bank(
            bank_id=bank_id,
            name=f"PromiseKeeper Customer {customer_id}",
            background="Private customer support history for PromiseKeeper."
        )

        print(f"Bank ready: {bank_id}")

    # Store different memories for each customer.
    retain_memory(
        customer_id=1,
        content="Test customer 1 prefers email communication.",
        context="PromiseKeeper isolation test"
    )

    retain_memory(
        customer_id=2,
        content="Test customer 2 prefers phone communication.",
        context="PromiseKeeper isolation test"
    )

    print("\nBoth customer memories stored.")

    # Recall each customer's own memory.
    for customer_id in [1, 2]:
        result = recall_memory(
            customer_id=customer_id,
            query="What communication method does this customer prefer?"
        )

        print(f"\nCustomer {customer_id} memories:")

        for memory in result.results:
            print("-", memory.text)

    print("\nCUSTOMER MEMORY ISOLATION TEST COMPLETED!")

except Exception as error:
    print("\nTEST FAILED:")
    print(type(error).__name__, error)

finally:
    close_hindsight_client()
