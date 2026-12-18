
from app.services.hindsight_service import (
    retain_memory,
    recall_memory,
    reflect_memory,
    BANK_ID,
    close_hindsight_client
)

try:
    print("\n===== TEST 1: RETAIN =====")

    retain_result = retain_memory(
        content=(
            "Customer Rahul reported that his wireless headphones "
            "were defective. Support promised to investigate the "
            "issue and process an eligible refund within three "
            "business days. The refund is currently processing."
        ),
        context="PromiseKeeper test customer ID 999"
    )

    print("Memory retained successfully!")
    print(retain_result)

    print("\n===== TEST 2: RECALL =====")

    recall_result = recall_memory(
        "What issue did customer Rahul report, and what refund was promised?"
    )

    print("Recall result:")
    print(recall_result)

    print("\n===== TEST 3: REFLECT =====")

    reflect_result = reflect_memory(
        "Summarize the customer's issue, support promise, "
        "and any outstanding action."
    )

    print("Reflection result:")
    print(reflect_result)

    print("\nALL THREE OPERATIONS TESTED!")

except Exception as error:
    print("\nHINDSIGHT OPERATION FAILED:")
    print(type(error).__name__, error)

finally:
    close_hindsight_client()
