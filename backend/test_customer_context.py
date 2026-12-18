
from app.database import SessionLocal
from app.services.customer_context_service import get_customer_context

db = SessionLocal()

try:
    context = get_customer_context(
        customer_id=2,
        db=db
    )

    print("\nCUSTOMER DATABASE CONTEXT")
    print("=" * 50)
    print(context)

except Exception as error:
    print("CONTEXT RETRIEVAL FAILED:")
    print(error)

finally:
    db.close()
