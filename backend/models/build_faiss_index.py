# build_faiss_index.py
import os, json, math, argparse
from pathlib import Path
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
from tqdm import tqdm

def load_texts(jsonl_paths):
    out=[]
    for p in jsonl_paths:
        with open(p, "r", encoding="utf8") as f:
            for line in f:
                if not line.strip(): continue
                j = json.loads(line)
                out.append(j.get("text",""))
    return out

def main(input_files, model_name="all-MiniLM-L6-v2", out_dir="./models", batch_size=64):
    os.makedirs(out_dir, exist_ok=True)
    texts = load_texts(input_files)
    print("Total texts:", len(texts))
    model = SentenceTransformer(model_name)

    # encode in batches
    embeddings = []
    for i in tqdm(range(0, len(texts), batch_size)):
        batch = texts[i:i+batch_size]
        embs = model.encode(batch, convert_to_numpy=True, show_progress_bar=False)
        embeddings.append(embs)
    emb_mat = np.vstack(embeddings).astype("float32")

    # normalize for cosine similarity
    faiss.normalize_L2(emb_mat)

    dim = emb_mat.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(emb_mat)
    idx_path = Path(out_dir)/"faiss_index.bin"
    faiss.write_index(index, str(idx_path))
    print("Saved FAISS index to", idx_path)

    # save metadata: texts and embeddings (embeddings optional but useful)
    meta = {}
    for i, t in enumerate(texts):
        meta[str(i)] = {"text": t}
    meta_path = Path(out_dir)/"faiss_meta.json"
    with open(meta_path, "w", encoding="utf8") as f:
        json.dump(meta, f, ensure_ascii=False)
    print("Saved metadata to", meta_path)

if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", nargs="+", required=True, help="List of jsonl files to index")
    parser.add_argument("--model", default="all-MiniLM-L6-v2")
    parser.add_argument("--out", default="./models")
    args = parser.parse_args()
    main(args.inputs, model_name=args.model, out_dir=args.out)
