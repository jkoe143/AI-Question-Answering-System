import os
import numpy as np
from sentence_transformers import SentenceTransformer 

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
dataset_dir = "../dataset"

for filename in sorted(os.listdir(dataset_dir)):
    if filename.endswith("_chunks.txt"):
        with open(os.path.join(dataset_dir, filename), "r", encoding="utf-8") as f:
            chunks = f.read().split("\n------\n")
        emb_matrix = model.encode(chunks, convert_to_numpy=True, normalize_embeddings=True)
        np.save(f"../dataset/{filename}_embeddings.npy", emb_matrix)

print("Chunks converted into vector embeddings!")