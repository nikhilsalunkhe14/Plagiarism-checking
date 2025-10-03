# streamlit_app.py
import streamlit as st
import os, json, random, tempfile
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import plotly.graph_objects as go

# Optional imports
try:
    from ollama import Client as OllamaClient
except Exception:
    OllamaClient = None

try:
    import whisper
except Exception:
    whisper = None

# ---------- Config ----------
ROOT = Path(__file__).parent.resolve()
DATA_PATHS = [ROOT / "data" / "all.jsonl"]
DATA_PATH = next((p for p in DATA_PATHS if p.exists()), None)

st.set_page_config(page_title="AI/Human & Plagiarism Detector", layout="wide")

# ---------- Load JSONL ----------
@st.cache_data
def load_all_jsonl(path):
    records = []
    if not path or not Path(path).exists():
        return records
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                records.append(json.loads(line))
            except:
                continue
    return records

records = load_all_jsonl(DATA_PATH) if DATA_PATH else []

# ---------- Build corpora ----------
@st.cache_data
def build_corpora(records):
    ai_texts, human_texts, all_texts, questions = [], [], [], []
    for r in records:
        q = r.get("question") or r.get("text")
        if q: questions.append(q)
        ai = r.get("chatgpt_answers") or r.get("ai_answers") or []
        human = r.get("human_answers") or []
        if isinstance(ai, list): ai_texts += ai; all_texts += ai
        if isinstance(human, list): human_texts += human; all_texts += human
    return {"questions": questions, "ai_texts": ai_texts, "human_texts": human_texts, "all_texts": all_texts}

corpora = build_corpora(records)

# ---------- Vectorizer ----------
@st.cache_resource
def make_vectorizer(corpus_texts):
    if not corpus_texts:
        corpus_texts = ["placeholder"]
    vec = TfidfVectorizer(ngram_range=(1,2), max_features=20000, stop_words="english")
    vec.fit(corpus_texts)
    return vec

vectorizer = make_vectorizer(corpora["all_texts"] + corpora["ai_texts"] + corpora["human_texts"])

# ---------- Ollama ----------
def generate_question_ollama():
    if not OllamaClient:
        return None
    try:
        client = OllamaClient()
        resp = client.chat(
            model="opencoder:1.5b",
            messages=[{"role":"user","content":"Give me one concise HR-style situational interview question (1 sentence)."}]
        )
        return resp["message"]["content"].strip()
    except Exception as e:
        st.warning(f"Ollama failed: {e}")
        return None

# ---------- Analysis ----------
def analyze_answer_tfidf(answer, vectorizer, ai_texts, human_texts, all_texts, top_k=4):
    base_corpus = (ai_texts or []) + (human_texts or []) + [answer]
    tfidf = vectorizer.transform(base_corpus)
    n_ai, n_h = len(ai_texts), len(human_texts)
    user_vec = tfidf[-1].toarray()

    centroid_ai = tfidf[:n_ai].mean(axis=0).A1 if n_ai > 0 else None
    centroid_h = tfidf[n_ai:n_ai+n_h].mean(axis=0).A1 if n_h > 0 else None
    centroid_all = tfidf[:-1].mean(axis=0).A1 if (n_ai+n_h) > 0 else None

    sim_ai = float(cosine_similarity(user_vec, centroid_ai.reshape(1, -1))[0][0]) if centroid_ai is not None else 0
    sim_h = float(cosine_similarity(user_vec, centroid_h.reshape(1, -1))[0][0]) if centroid_h is not None else 0
    sim_all = float(cosine_similarity(user_vec, centroid_all.reshape(1, -1))[0][0]) if centroid_all is not None else 0

    denom = sim_ai + sim_h + 1e-9
    ai_prob = (sim_ai/denom) if denom > 0 else 0.5
    human_prob = 1-ai_prob

    neighbor_score = []
    if all_texts:
        all_vecs = vectorizer.transform(all_texts)
        sims = cosine_similarity(user_vec, all_vecs)[0]
        sort_idx = np.argsort(-sims)[:top_k]
        for idx in sort_idx:
            neighbor_score.append({"text": all_texts[int(idx)], "similarity": float(sims[int(idx)])})

    plag_percent = max(cosine_similarity(user_vec, vectorizer.transform(all_texts))[0])*100 if all_texts else 0

    import re
    sentences = [s.strip() for s in re.split(r'(?<=[.?!])\s+', answer) if s.strip()]
    sentence_scores = []
    for s in sentences:
        vec_s = vectorizer.transform([s]).toarray()
        s_ai = float(cosine_similarity(vec_s, centroid_ai.reshape(1, -1))[0][0]) if centroid_ai is not None else 0
        s_h = float(cosine_similarity(vec_s, centroid_h.reshape(1, -1))[0][0]) if centroid_h is not None else 0
        s_denom = s_ai+s_h+1e-9
        s_ai_p = (s_ai/s_denom) if s_denom>0 else 0.5
        sentence_scores.append({
            "sentence": s,
            "ai_percentage": round(s_ai_p*100,2),
            "human_percentage": round((1-s_ai_p)*100,2),
            "label": "AI" if s_ai_p>0.5 else "Human"
        })

    return {
        "ai_probability": round(ai_prob*100,2),
        "human_probability": round(human_prob*100,2),
        "neighbors": neighbor_score,
        "plagiarism": round(plag_percent,2),
        "sentence_scores": sentence_scores
    }

# ---------- Whisper ----------
def transcribe_file(file_obj):
    if whisper is None:
        st.error("Whisper not installed.")
        return ""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmpf:
        tmpf.write(file_obj.read())
        path = tmpf.name
    model = whisper.load_model("base")
    res = model.transcribe(path)
    os.remove(path)
    return res.get("text","")

# ---------- UI ----------
st.title("HR AI/Human Detector & Plagiarism Checker")

st.sidebar.header("Options")
source = st.sidebar.selectbox("Question source", ["ollama","jsonl"])
use_audio = st.sidebar.checkbox("Enable audio transcription", value=False)

# Question
if source=="ollama":
    qtext = generate_question_ollama() or "Describe how you would prioritize conflicting tasks."
else:
    qlist = corpora["questions"]
    qtext = random.choice(qlist) if qlist else "Describe how you would prioritize conflicting tasks."

st.subheader("Question:")
st.info(qtext)

# Answer input
answer_text = st.text_area("Your Answer", height=200)

audio_file = st.file_uploader("Upload voice reply", type=["wav","mp3"]) if use_audio else None
if audio_file and use_audio:
    st.write("Transcribing...")
    answer_text = transcribe_file(audio_file)

if st.button("Analyze Answer"):
    if not answer_text.strip():
        st.warning("Type or upload an answer first.")
    else:
        with st.spinner("Analyzing..."):
            result = analyze_answer_tfidf(answer_text, vectorizer, corpora["ai_texts"], corpora["human_texts"], corpora["all_texts"])

        # Results
        ai_p, hu_p = result["ai_probability"], result["human_probability"]
        st.metric("Prediction", "AI" if ai_p>hu_p else "Human")
        colA,colB = st.columns(2)
        colA.metric("AI Score", f"{ai_p}%")
        colB.metric("Human Score", f"{hu_p}%")

        # Pie chart
        fig = go.Figure(data=[go.Pie(labels=["AI","Human"], values=[ai_p,hu_p], hole=0.55)])
        st.plotly_chart(fig)

        st.write(f"**Plagiarism:** {result['plagiarism']}%")

        st.markdown("### Sentence Analysis")
        for s in result["sentence_scores"]:
            color = "#ffe5e5" if s["label"]=="AI" else "#e5ffe5"
            st.markdown(f"<div style='background:{color};padding:10px;margin:5px;border-radius:8px;'><b>{s['label']}</b> — {s['sentence']} ({s['ai_percentage']}% AI)</div>", unsafe_allow_html=True)

        if result["neighbors"]:
            st.markdown("### Similar Answers")
            for nb in result["neighbors"]:
                st.write(f"- {nb['text'][:200]}... ({round(nb['similarity']*100,2)}% similar)")
