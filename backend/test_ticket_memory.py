
from app.services.hindsight_service import (
    recall_memory,
    close_hindsight_client
)

CUSTOMER_ID = 2

try:
    print("Checking memories for customer 2...")

    result = recall_memory(
        customer_id=CUSTOMER_ID,
        query="What support issue did this customer report most recently?"
    )

    print("\nHINDSIGHT RECALL RESULT:")
    print(result)

except Exception as error:
    print("\nMEMORY RECALL FAILED:")
    print(error)

finally:
    close_hindsight_client()
    print("\nHindsight client closed.")
