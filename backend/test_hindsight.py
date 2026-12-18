
from app.services.hindsight_service import client, BANK_ID

try:
    print("Checking Hindsight Cloud connection...")

    result = client.recall(
        bank_id=BANK_ID,
        query="Find any existing customer support memories.",
        budget="low"
    )

    print("HINDSIGHT CONNECTION SUCCESSFUL!")
    print("Memory bank:", BANK_ID)
    print("Retrieved memories:", len(result.results))

except Exception as error:
    print("HINDSIGHT CONNECTION FAILED")
    print("Error:", error)

finally:
    client.close()
