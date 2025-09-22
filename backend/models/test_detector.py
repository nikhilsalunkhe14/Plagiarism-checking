# test_detector.py
import joblib
import numpy as np

# Load trained detector
clf = joblib.load("ai_detector.pkl")

# Example: [ppl, burst, wc, avg_word_len, uniq_ratio]
# Replace this with real extracted features later
sample = np.array([[20.3, 15.2, 100, 4.5, 0.72]])

pred = clf.predict(sample)
prob = clf.predict_proba(sample)[:, 1]

print("Prediction:", "AI" if pred[0] == 1 else "Human")
print("Confidence (AI probability):", prob[0])
