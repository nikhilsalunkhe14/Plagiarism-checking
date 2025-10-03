# backend/question_api.py
from fastapi import APIRouter
from ollama import Client

router = APIRouter()

@router.get("/generate-question")
async def generate_question():
    try:
        client = Client()
        resp = client.chat(
            model="opencoder:1.5b",
            messages=[{
                "role": "user",
                "content": "Give me one situational HR interview question in 1 sentence."
            }]
        )
        return {"question": resp["message"]["content"].strip()}
    except Exception as e:
        return {"question": "Describe how you would prioritize conflicting tasks.", "error": str(e)}
