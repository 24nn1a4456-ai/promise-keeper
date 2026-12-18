
from app.routes.ai_support import AISupportRequest

try:
    AISupportRequest(
        customer_id=2,
        message="A" * 5001
    )

    print("TEST FAILED: Oversized message was accepted.")

except Exception as error:
    print("TEST PASSED: Oversized message rejected.")
    print(error)
