import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

api_key = os.getenv("HINDSIGHT_API_KEY")
base_url = os.getenv("HINDSIGHT_BASE_URL")

if not api_key or not base_url:
    raise ValueError("Hindsight API key or URL is missing from .env")

client = Hindsight(
    base_url=base_url,
    api_key=api_key
)

try:
    bank = client.create_bank(
        bank_id="promise-keeper-support",
        name="PromiseKeeper Customer Support",
        background=(
            "Remember customer complaints, support commitments, "
            "previous interactions and verified resolution outcomes."
        )
    )

    print("Hindsight memory bank created successfully!")
    print(bank)

except Exception as error:
    print("Hindsight setup failed:")
    print(error)

finally:
    client.close()