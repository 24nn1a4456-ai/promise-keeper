import os
from dotenv import load_dotenv
from groq import Groq
from hindsight_client import Hindsight

# Load environment variables
load_dotenv()

# Connect to Groq
groq_client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# Connect to Hindsight
hindsight_client = Hindsight(
    base_url=os.getenv("HINDSIGHT_BASE_URL"),
    api_key=os.getenv("HINDSIGHT_API_KEY")
)

# Existing Hindsight memory bank
BANK_ID = "promise-keeper-support"


def generate_response(customer_message, customer_id):

    customer_id = customer_id.strip().upper()
    customer_tag = f"user:{customer_id}"

    print("\n[1] Retrieving customer memories...")

    # STEP 1: Retrieve previous customer conversations
    try:
        memory_response = hindsight_client.recall(
            bank_id=BANK_ID,
            query=customer_message,
            tags=[customer_tag],
            tags_match="any_strict",
            max_tokens=2000,
            budget="mid"
        )

        print("[SUCCESS] Hindsight retrieval completed.")

        # Convert retrieved memories into text
        if hasattr(memory_response, "model_dump"):
            memory_context = str(memory_response.model_dump())
        else:
            memory_context = str(memory_response)

        if not memory_context:
            memory_context = "No previous customer history available."

        print("\nRetrieved memory:")
        print(memory_context)

    except Exception as error:
        print("[ERROR] Memory retrieval failed:", error)
        memory_context = "Previous customer memories could not be retrieved."

    # STEP 2: Generate response using Groq
    print("\n[2] Generating AI response...")

    prompt = f"""
    You are PromiseKeeper AI, a professional customer support agent.

    Your responsibilities:
    1. Understand customer complaints.
    2. Respond politely and empathetically.
    3. Remember previous customer conversations.
    4. Identify promises and commitments.
    5. Never invent refund dates or delivery dates.
    6. Never claim a refund was processed without verification.
    7. Escalate unresolved complaints when appropriate.

    IMPORTANT:
    Use the previous customer memories to understand follow-up messages.
    Do not confuse historical promises with verified completed actions.
    Only use information belonging to this customer.

    Customer ID:
    {customer_id}

    Previous Customer History:
    {memory_context}

    Current Customer Message:
    {customer_message}

    Generate a professional response using the previous history
    whenever it is relevant.
    """

    try:
        completion = groq_client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": "You are PromiseKeeper AI Customer Support Agent."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3
        )

        ai_response = completion.choices[0].message.content

        print("[SUCCESS] AI response generated.")

    except Exception as error:
        print("[ERROR] Groq failed:", error)
        return "Unable to generate response. Please try again."

    # STEP 3: Store conversation in Hindsight
    print("\n[3] Saving conversation to Hindsight...")

    try:
        hindsight_client.retain(
            bank_id=BANK_ID,
            content=f"""
            Customer ID: {customer_id}

            Customer Message:
            {customer_message}

            AI Response:
            {ai_response}
            """,
            context=f"Customer support conversation for {customer_id}",
            tags=[customer_tag]
        )

        print("[SUCCESS] Conversation stored successfully.")

    except Exception as error:
        print("[ERROR] Memory storage failed:", error)

    return ai_response


# Main program
if __name__ == "__main__":

    print("\nPromiseKeeper AI Customer Support Agent")
    print("----------------------------------------")

    try:
        customer_id = input("Enter Customer ID: ").strip()
        customer_message = input("Enter Customer Message: ").strip()

        if not customer_id or not customer_message:
            print("Please enter both customer ID and message.")

        else:
            response = generate_response(
                customer_message,
                customer_id
            )

            print("\nAI Response:")
            print(response)

    finally:
        hindsight_client.close()