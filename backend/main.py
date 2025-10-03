# backend/main.py
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from dotenv import load_dotenv
import os
import random
import json
import whisper
from ollama import Client
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os, random, json
from pymongo import MongoClient
from pydantic import BaseModel
import joblib
import whisper
from fastapi import FastAPI
from backend.question_api import router as question_router

app = FastAPI()
app.include_router(question_router)


# -----------------------
# App Setup
# -----------------------
app = FastAPI()
load_dotenv()

# -----------------------
# MongoDB Connection
# -----------------------
MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["candid"]  # Database name
users_collection = db["users"]
answers_collection = db["answers"]

# -----------------------
# Allow frontend
# -----------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------
# Ollama Client
# -----------------------
ollama_client = Client()

# -----------------------
# User Save
# -----------------------
@app.post("/save-user")
async def save_user(request: Request):
    data = await request.json()
    print("Received data from frontend:", data)

    user = {
        "name": data.get("name"),
        "email": data.get("email"),
        "clerk_id": data.get("clerk_id")
    }
    users_collection.insert_one(user)
    return {"message": "User saved successfully!"}

# -----------------------
# Load Questions (JSONL fallback)
# -----------------------
QUESTIONS_PATH = os.path.join("backend", "data", "ai_generated.jsonl")

def load_questions():
    questions = []
    if os.path.exists(QUESTIONS_PATH):
        with open(QUESTIONS_PATH, "r", encoding="utf8") as f:
            for line in f:
                try:
                    obj = json.loads(line.strip())
                    if "question" in obj:
                        questions.append(obj["question"])
                except Exception:
                    continue
    return questions

questions_pool = load_questions()

# PyArrow fix only if you import pyarrow anywhere (optional)
try:
    import pyarrow as pa
    if not hasattr(pa, "PyExtensionType"):
        pa.PyExtensionType = pa.ExtensionType
except Exception:
    pass

from detector_api import router as detector_router

load_dotenv()
app = FastAPI()
# (rest of your main.py unchanged)
app.include_router(detector_router, prefix="/detector", tags=["detector"])

# -----------------------
# Generate Random Question
# -----------------------
@app.get("/generate-question")
def generate_question(source: str = "ollama"):
    """
    Generate an interview question.
    - source=jsonl → load from dataset
    - source=ollama → use local LLM (opencoder:1.5b)
    """
    try:
        if source == "jsonl" and questions_pool:
            return {"question": random.choice(questions_pool)}

        elif source == "ollama":
            response = ollama_client.chat(
                model="opencoder:1.5b",
                messages=[
                    {"role": "user", "content": "Give me a situational HR-style interview question."}
                ]
            )
            return {"question": response["message"]["content"]}

        else:
            return {"question": "Describe how you would prioritize conflicting tasks."}

    except Exception as e:
        print("⚠️ Error generating question:", e)
        return {"question": "Describe how you would prioritize conflicting tasks."}

# -----------------------
# Transcribe Voice (Whisper)
# -----------------------
@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    audio_bytes = await file.read()
    audio_path = f"temp_{file.filename}"
    with open(audio_path, "wb") as f:
        f.write(audio_bytes)

    model = whisper.load_model("base")
    result = model.transcribe(audio_path)
    os.remove(audio_path)

    return {"transcript": result["text"]}

# -----------------------
# Save Answer
# -----------------------
@app.post("/submit-answer")
async def submit_answer(request: Request):
    data = await request.json()
    question = data.get("question")
    answer = data.get("answer")
    user_id = data.get("user_id", "guest")

    entry = {"user_id": user_id, "question": question, "answer": answer}
    answers_collection.insert_one(entry)

    return {"message": "Answer saved successfully!"}

# -----------------------
# Include Detector Router
# -----------------------
from detector_api import router as detector_router
app.include_router(detector_router, prefix="/detector", tags=["detector"])
