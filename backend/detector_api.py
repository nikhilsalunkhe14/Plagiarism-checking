# backend/detector_api.py
import os
import json
import random
import re
from typing import List, Optional

import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

# Embedding model
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Ollama client (local LLM)
try:
    from ollama import Client as OllamaClient
    OLLAMA_AVAILABLE = True
except Exception:
    OLLAMA_AVAILABLE = False

# -------------------------
# Config / Paths / Params
# -------------------------
DATA_TEXTS = "backend/data/texts.jsonl"           # optional single file containing all texts
AI_JSONL = "backend/data/ai_generated.jsonl"      # dataset of AI texts (jsonl lines)
HUMAN_JSONL = "backend/data/human_answers.jsonl"  # dataset of human texts (jsonl lines)
ALL_JSONL = "backend/data/all.jsonl"              # optional full HC3-like file

EMBED_MODEL_NAME = "all-mpnet-base-v2"  # accurate SBERT model
SIM_PLAG_THRESHOLD = 0.92               # similarity threshold => mark plagiarism 100%
SIM_NEIGHBORS = 5                       # number of neighbors to return
SENTENCE_SIM_THRESHOLD = 0.70           # sentence-level threshold for strong AI similarity

# -------------------------
# Load embedding model
# -------------------------
embed_model = SentenceTransformer(EMBED_MODEL_NAME)

# -------------------------
# Load stored corpora
# -------------------------
def load_texts_from_jsonl(path: str, key_candidates: List[str] = None) -> List[str]:
    key_candidates = key_candidates or ["text", "question", "answer", "human_answers", "chatgpt_answers"]
    texts = []
    if not os.path.exists(path):
        return texts
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except Exception:
                # fallback: treat each line as raw text
                texts.append(line.strip())
                continue
            # look for text fields
            found = False
            for k in key_candidates:
                if k in obj and obj[k]:
                    # if it's a list, join
                    if isinstance(obj[k], list):
                        texts.append(" ".join(obj[k]))
                    else:
                        texts.append(str(obj[k]))
                    found = True
                    break
            if not found:
                # heuristic: join any string values
                joined = " ".join([str(v) for v in obj.values() if isinstance(v, str)])
                if joined:
                    texts.append(joined)
    return texts

ai_texts = load_texts_from_jsonl(AI_JSONL)
human_texts = load_texts_from_jsonl(HUMAN_JSONL)
all_texts = load_texts_from_jsonl(ALL_JSONL) or (ai_texts + human_texts)

# Precompute embeddings (empty arrays if none)
ai_embs = embed_model.encode(ai_texts, convert_to_numpy=True) if ai_texts else np.zeros((0, embed_model.get_sentence_embedding_dimension()))
human_embs = embed_model.encode(human_texts, convert_to_numpy=True) if human_texts else np.zeros((0, embed_model.get_sentence_embedding_dimension()))
all_embs = embed_model.encode(all_texts, convert_to_numpy=True) if all_texts else np.zeros((0, embed_model.get_sentence_embedding_dimension()))

# Precompute centroids (None when empty)
centroid_ai = np.mean(ai_embs, axis=0, keepdims=True) if ai_embs.size else None
centroid_human = np.mean(human_embs, axis=0, keepdims=True) if human_embs.size else None
centroid_all = np.mean(all_embs, axis=0, keepdims=True) if all_embs.size else None

# Ollama client (if available)
ollama_client = OllamaClient() if OLLAMA_AVAILABLE else None

# -------------------------
# Router & Request models
# -------------------------
router = APIRouter()

class CheckRequest(BaseModel):
    answer: str

# Helper: ask ollama to classify AI-likelihood; prompt asks for JSON: {"ai_prob":0.82}
def ollama_ai_probability(text: str) -> Optional[float]:
    if not OLLAMA_AVAILABLE or ollama_client is None:
        return None
    try:
        prompt = (
            "You are an assistant that only outputs strict JSON.\n"
            "Given the following text, estimate the probability the text was generated entirely by an AI model.\n"
            "Return a JSON object exactly like: {\"ai_prob\": 0.82}\n\n"
            "Text:\n"
            f"{text}\n"
        )
        resp = ollama_client.chat(model="opencoder:1.5b", messages=[{"role":"user","content":prompt}], timeout=30)
        # Ollama may return a nested structure; attempt to find JSON
        content = resp.get("message", {}).get("content", "") if isinstance(resp, dict) else str(resp)
        # find JSON substring
        import re, json
        m = re.search(r"\{.*\}", content, flags=re.DOTALL)
        if m:
            obj = json.loads(m.group(0))
            return float(obj.get("ai_prob", obj.get("ai_probability", obj.get("prob", 0.0))))
    except Exception:
        pass
    return None

@router.post("/check-answer")
async def check_answer(req: CheckRequest):
    text = (req.answer or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Empty input text")
    # 1) embed the user text
    user_emb = embed_model.encode([text], convert_to_numpy=True)  # shape (1, dim)
    # 2) plagiarism: compute cosine similarity vs all_embs
    max_sim_all = 0.0
    plag_match = None
    if all_embs.size:
        sims_all = cosine_similarity(user_emb, all_embs)[0]  # vector
        idx = int(np.argmax(sims_all))
        max_sim_all = float(sims_all[idx])
        plag_match = {
            "text": all_texts[idx],
            "similarity": float(max_sim_all)
        }

    plagiarism_percent = 100.0 if max_sim_all >= SIM_PLAG_THRESHOLD else round(max_sim_all * 100, 2)

    # 3) AI-probability signals:
    #  - ollama (if available) -> ai_prob_ollama (0..1)
    ai_prob_ollama = None
    try:
        ai_prob_ollama = ollama_ai_probability(text)
    except Exception:
        ai_prob_ollama = None

    #  - centroid-based semantic signal: compare to centroids
    sim_ai_centroid = None
    sim_h_centroid = None
    if centroid_ai is not None:
        sim_ai_centroid = float(cosine_similarity(user_emb, centroid_ai)[0][0])
    if centroid_human is not None:
        sim_h_centroid = float(cosine_similarity(user_emb, centroid_human)[0][0])

    # heuristics to combine:
    # prefer ollama if available; otherwise use centroid ratio
    combined_ai_prob = None
    if ai_prob_ollama is not None:
        combined_ai_prob = ai_prob_ollama
    else:
        # if both centroids present, compute soft ratio
        a = sim_ai_centroid or 0.0
        h = sim_h_centroid or 0.0
        denom = a + h + 1e-9
        combined_ai_prob = (a / denom) if denom > 0 else 0.5

    # small boost if plagiarism against AI corpus with high similarity
    if max_sim_all >= SIM_PLAG_THRESHOLD:
        # if the matched text label is from ai_texts, push AI prob up
        # we don't have labels in all_texts; do heuristic: if matched text appears in ai_texts list
        is_ai_match = any(plag_match["text"] == t for t in ai_texts) if ai_texts else False
        if is_ai_match:
            combined_ai_prob = max(combined_ai_prob, 0.99)

    # Final percentages
    ai_percentage = round(combined_ai_prob * 100, 2)
    human_percentage = round((1.0 - combined_ai_prob) * 100, 2)

    # 4) Nearest neighbors (top K)
    neighbors = []
    if all_embs.size:
        sims = cosine_similarity(user_emb, all_embs)[0]
        top_idx = np.argsort(-sims)[:SIM_NEIGHBORS]
        for rank, idx in enumerate(top_idx):
            label = "AI" if any(all_texts[idx] == t for t in ai_texts) else "Human"
            neighbors.append({
                "rank": int(rank + 1),
                "text": all_texts[int(idx)][:800] + ("..." if len(all_texts[int(idx)]) > 800 else ""),
                "label": label,
                "similarity": float(sims[int(idx)])
            })
    else:
        # mocked neighbors
        for i in range(3):
            neighbors.append({"rank": i+1, "text": f"Sample neighbor {i+1}", "label": random.choice(["AI","Human"]), "similarity": round(random.random(),3)})

    # 5) Sentence-level analysis: split and check sentence sim to centroids
    sents = [s.strip() for s in re.split(r'(?<=[.?!])\s+', text) if s.strip()]
    if not sents:
        sents = [text]
    sentence_scores = []
    for s in sents:
        s_emb = embed_model.encode([s], convert_to_numpy=True)
        s_sim_ai = float(cosine_similarity(s_emb, centroid_ai)[0][0]) if centroid_ai is not None else 0.0
        s_sim_h = float(cosine_similarity(s_emb, centroid_human)[0][0]) if centroid_human is not None else 0.0
        denom = s_sim_ai + s_sim_h + 1e-9
        s_ai_prob = (s_sim_ai / denom) if denom > 0 else 0.5
        # if sentence is very similar to any all_texts sentence, mark plagiarism at sentence-level
        s_plag = 0.0
        if all_embs.size:
            sims = cosine_similarity(s_emb, all_embs)[0]
            s_plag = float(np.max(sims))
        sentence_scores.append({
            "sentence": s,
            "ai_percentage": round(s_ai_prob * 100, 2),
            "human_percentage": round((1 - s_ai_prob) * 100, 2),
            "plagiarism": round(s_plag * 100, 2),
            "label": "AI" if s_ai_prob > 0.5 else "Human"
        })

    return {
        "prediction": "AI" if combined_ai_prob > 0.5 else "Human",
        "ai_percentage": ai_percentage,
        "human_percentage": human_percentage,
        "plagiarism_percent": plagiarism_percent,
        "plagiarism_match": plag_match,
        "neighbors": neighbors,
        "sentence_scores": sentence_scores,
    }
