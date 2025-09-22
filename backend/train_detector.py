# train_detector.py (FINAL CLEAN)
import os, json, math, argparse
from pathlib import Path
from tqdm import tqdm
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
import joblib
import faiss

# Transformers for perplexity
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

print("🚀 Running train_detector.py (final clean version)")

# -----------------------------
# Helper Functions
# -----------------------------
def load_jsonl(path, label):
    arr = []
    with open(path, "r", encoding="utf8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            text = obj.get("text") or obj.get("answer") or ""
            if text.strip():
                obj["text"] = text
                obj["label"] = label
                arr.append(obj)
    return arr

def burstiness(text):
    sents = [s.strip() for s in text.replace("?", ".").replace("!", ".").split(".") if s.strip()]
    lens = [len(s.split()) for s in sents] if sents else [len(text.split())]
    return float(np.var(lens)) if len(lens)>0 else 0.0

def avg_word_len(text):
    words = [w for w in text.split() if w.isalpha()]
    return float(np.mean([len(w) for w in words])) if words else 0.0

def uniq_word_ratio(text):
    words = [w.lower().strip(".,!?;:()[]") for w in text.split() if w]
    if not words: return 0.0
    return len(set(words))/len(words)

# -----------------------------
# Perplexity Calculator
# -----------------------------
class PerplexityCalculator:
    def __init__(self, model_name="gpt2", device=None):
        self.model_name = model_name
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        print("Loading LM for perplexity:", model_name, "device:", self.device)
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name).to(self.device)
        self.model.eval()

    def perplexity(self, text):
        enc = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=512).to(self.device)
        with torch.no_grad():
            outputs = self.model(**enc, labels=enc["input_ids"])
            loss = outputs.loss.item()
        try:
            ppl = math.exp(loss)
        except OverflowError:
            ppl = float("inf")
        return float(ppl)

# -----------------------------
# Feature Extraction
# -----------------------------
def extract_features(items, calc_ppl=None):
    rows = []
    for it in tqdm(items):
        text = it.get("text", "")
        wc = len(text.split())
        b = burstiness(text)
        awl = avg_word_len(text)
        uniq = uniq_word_ratio(text)
        ppl = -1.0
        if calc_ppl is not None:
            try:
                ppl = calc_ppl.perplexity(text)
            except Exception as e:
                print("Perplexity error:", e)
        rows.append({
            "text": text,
            "label": it.get("label", 0),
            "wc": wc,
            "burst": b,
            "avg_word_len": awl,
            "uniq_ratio": uniq,
            "ppl": ppl if ppl > 0 else -1.0
        })
    return pd.DataFrame(rows)

# -----------------------------
# Main Training
# -----------------------------
def main(ai_path="ai_generated.jsonl", human_path="human_answers.jsonl", out_dir="./models", model_name="gpt2"):
    os.makedirs(out_dir, exist_ok=True)
    ai = load_jsonl(ai_path, label=1)
    human = load_jsonl(human_path, label=0)
    data = ai + human
    print(f"Loaded samples: {len(data)} (AI={len(ai)}, Human={len(human)})")

    # Init perplexity
    calc_ppl = PerplexityCalculator(model_name=model_name)

    # Extract features
    df = extract_features(data, calc_ppl=calc_ppl)
    if (df["ppl"] < 0).any():
        median_ppl = df.loc[df["ppl"]>0, "ppl"].median()
        df["ppl"] = df["ppl"].apply(lambda x: median_ppl if x<=0 else x)

    # Features + labels
    X = df[["ppl","burst","wc","avg_word_len","uniq_ratio"]].values.astype("float32")
    y = df["label"].values
    texts = df["text"].tolist()

    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # Train model
    clf = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
    print("Training classifier...")
    clf.fit(X_train, y_train)

    # Eval
    pred = clf.predict(X_test)
    prob = clf.predict_proba(X_test)[:,1]
    print(classification_report(y_test, pred))
    try:
        print("ROC AUC:", roc_auc_score(y_test, prob))
    except:
        pass

    # Save model
    model_path = Path(out_dir) / "ai_detector.pkl"
    joblib.dump(clf, str(model_path))
    print("✅ Saved detector to", model_path)

    # Save feature preview
    df_out = Path(out_dir) / "features_preview.csv"
    df.to_csv(df_out, index=False)
    print("📄 Saved feature preview to", df_out)

    # Build FAISS index
    dim = X.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(X.astype("float32"))
    faiss_path = Path(out_dir) / "faiss.index"
    faiss.write_index(index, str(faiss_path))
    print("✅ Saved FAISS index to", faiss_path)

    # Save labels
    labels_path = Path(out_dir) / "labels.npy"
    np.save(labels_path, y)
    print("✅ Saved labels to", labels_path)

    # Save texts
    texts_path = Path(out_dir) / "texts.jsonl"
    with open(texts_path, "w", encoding="utf-8") as f:
        for t in texts:
            f.write(json.dumps({"text": t}) + "\n")
    print("✅ Saved texts to", texts_path)

    print("\n🎉 All artifacts saved in", out_dir)

# -----------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ai", default="ai_generated.jsonl")
    parser.add_argument("--human", default="human_answers.jsonl")
    parser.add_argument("--out", default="./models")
    parser.add_argument("--lm", default="gpt2")
    args = parser.parse_args()
    main(ai_path=args.ai, human_path=args.human, out_dir=args.out, model_name=args.lm)
