import json
import os
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "data")

HUMAN_FILE = os.path.join(DATA_DIR, "human_answers.jsonl")
AI_FILE = os.path.join(DATA_DIR, "ai_generated.jsonl")
MODEL_FILE = os.path.join(BASE_DIR, "models", "detector.pkl")

os.makedirs(os.path.dirname(MODEL_FILE), exist_ok=True)

# ----------- Load Data -----------
texts, labels = [], []

for file, label in [(HUMAN_FILE, 0), (AI_FILE, 1)]:
    with open(file, "r", encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            texts.append(item["text"])
            labels.append(label)

print(f"Loaded {len(texts)} samples: {sum(np.array(labels)==0)} human, {sum(np.array(labels)==1)} AI")

# ----------- Features + Split -----------
vectorizer = TfidfVectorizer(max_features=5000, stop_words="english")
X = vectorizer.fit_transform(texts)
y = np.array(labels)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# ----------- Train Model -----------
clf = LogisticRegression(max_iter=200)
clf.fit(X_train, y_train)

# ----------- Evaluate -----------
y_pred = clf.predict(X_test)
print("\n📊 Classification Report:\n")
print(classification_report(y_test, y_pred, target_names=["Human", "AI"]))

# ----------- Save Model + Vectorizer -----------
joblib.dump({"vectorizer": vectorizer, "model": clf}, MODEL_FILE)
print(f"\n✅ Model saved to {MODEL_FILE}")
