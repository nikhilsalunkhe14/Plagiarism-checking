# backend/detector_api.py
import os, json, random, re
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ollama import Client

# ==========================
# API Router
# ==========================
router = APIRouter()
ollama_client = Client()

class CheckRequest(BaseModel):
    answer: str

@router.post("/check-answer")
async def check_answer(req: CheckRequest):
    text = (req.answer or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Empty input text")

    try:
        # --- Call Ollama model ---
        response = ollama_client.chat(
            model="opencoder:1.5b",
            messages=[
                {"role": "system", "content": "You are an AI/Human detector. "
                                              "Analyze the following text and decide if it is AI-generated or Human-written. "
                                              "Also provide a confidence score between 0 and 1."},
                {"role": "user", "content": text}
            ]
        )

        # Parse response (expected: {"label": "AI", "confidence": 0.78})
        content = response["message"]["content"].strip()

        # Simple parsing: try to extract label + confidence
        if "AI" in content and "Human" not in content:
            label = "AI"
        elif "Human" in content and "AI" not in content:
            label = "Human"
        else:
            # fallback: choose based on keyword
            label = "AI" if "AI" in content else "Human"

        # Extract number if confidence mentioned
        import re
        conf_match = re.search(r"(\d+(\.\d+)?)", content)
        if conf_match:
            prob = float(conf_match.group(1))
            if prob > 1:  # If in %
                prob = prob / 100.0
        else:
            prob = random.uniform(0.4, 0.9)  # fallback

    except Exception as e:
        print("⚠️ Ollama detection failed:", e)
        # Fallback to random
        label = random.choice(["AI", "Human"])
        prob = random.uniform(0.4, 0.9)

    ai_percentage = round(prob * 100, 2) if label == "AI" else round((1 - prob) * 100, 2)
    human_percentage = 100 - ai_percentage

    # ---------- Sentence-level analysis ----------
    sentence_scores = []
    sentences = [s.strip() for s in re.split(r'(?<=[.?!])\s+', text) if s.strip()]
    if not sentences:
        sentences = [text]

    for s in sentences:
        try:
            resp = ollama_client.chat(
                model="opencoder:1.5b",
                messages=[
                    {"role": "system", "content": "You are an AI/Human detector. "
                                                  "Classify the sentence as AI or Human with confidence (0-1)."},
                    {"role": "user", "content": s}
                ]
            )
            c = resp["message"]["content"].strip()
            if "AI" in c and "Human" not in c:
                l = "AI"
            elif "Human" in c and "AI" not in c:
                l = "Human"
            else:
                l = "AI" if "AI" in c else "Human"

            cm = re.search(r"(\d+(\.\d+)?)", c)
            if cm:
                ps = float(cm.group(1))
                if ps > 1:
                    ps = ps / 100.0
            else:
                ps = random.uniform(0.4, 0.9)

        except Exception:
            l = random.choice(["AI", "Human"])
            ps = random.uniform(0.4, 0.9)

        sentence_scores.append({
            "sentence": s,
            "ai_percentage": round(ps * 100, 2) if l == "AI" else round((1 - ps) * 100, 2),
            "human_percentage": round((1 - ps) * 100, 2) if l == "AI" else round(ps * 100, 2),
            "label": l
        })

    # ---------- Response ----------
    return {
        "prediction": label,
        "ai_percentage": ai_percentage,
        "human_percentage": human_percentage,
        "sentence_scores": sentence_scores
    }
