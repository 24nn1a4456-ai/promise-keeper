
from app.database import SessionLocal

from app.services.customer_context_service import (
    get_customer_context
)

from app.services.support_ai_service import (
    generate_support_response
)

from app.services.hindsight_service import (
    close_hindsight_client
)

from app.services.groq_service import (
    close_groq_client
)


CUSTOMER_ID = 2

CUSTOMER_MESSAGE = (
    "My wireless headphones are not charging. "
    "What is happening with my refund?"
)


db = SessionLocal()

try:
    # Step 1: Retrieve actual customer information from SQLite
    database_context = get_customer_context(
        customer_id=CUSTOMER_ID,
        db=db
    )

    print("DATABASE CONTEXT RETRIEVED SUCCESSFULLY")

    # Step 2: Retrieve customer memories and generate response
    response = generate_support_response(
        customer_id=CUSTOMER_ID,
        customer_message=CUSTOMER_MESSAGE,
        database_context=database_context
    )

    print("\nPROMISEKEEPER AI RESPONSE:")
    print(response)

except Exception as error:
    print("\nTEST FAILED:")
    print(error)

finally:
    db.close()
    close_hindsight_client()
    close_groq_client()
