# query_faiss.py
import faiss
import numpy as np
import json
from sentence_transformers import SentenceTransformer

INDEX_FILE = "faiss.index"
LABEL_FILE = "labels.npy"
TEXTS_FILE = "texts.jsonl"

def load_texts(path):
    arr = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            arr.append(json.loads(line)["text"])
    return arr

def main():
    # Load FAISS index
    index = faiss.read_index(INDEX_FILE)
    labels = np.load(LABEL_FILE)
    texts = load_texts(TEXTS_FILE)

    # Load embedding model
    model = SentenceTransformer("all-MiniLM-L6-v2")

    # Query
    query = "Describe a situation where you solved a conflict in a team"
    q_emb = model.encode([query], convert_to_numpy=True)

    # Search top 3
    D, I = index.search(q_emb, 3)
    for rank, idx in enumerate(I[0]):
        print(f"\nResult {rank+1}:")
        print("Text:", texts[idx][:200], "...")
        print("Label:", "AI" if labels[idx]==1 else "Human")
        print("Distance:", D[0][rank])

if __name__ == "__main__":
    main()
