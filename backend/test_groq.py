
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("ERROR: GROQ_API_KEY not found in .env")
else:
    try:
        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "user",
                    "content": "Reply with exactly: PromiseKeeper Groq connection successful!"
                }
            ],
            temperature=0
        )

        print("GROQ CONNECTION SUCCESSFUL!")
        print("AI response:", response.choices[0].message.content)

    except Exception as error:
        print("GROQ CONNECTION FAILED")
        print("Error:", error)

    finally:
        if "client" in locals():
            client.close()

