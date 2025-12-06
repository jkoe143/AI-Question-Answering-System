import numpy as np
import faiss 
import os

dataset_dir = "../dataset"

embeddings = []
for filename in sorted(os.listdir(dataset_dir)):
    if filename.endswith("_embeddings.npy"):
        matrix = np.load(os.path.join(dataset_dir, filename))
        embeddings.append(matrix)

if embeddings:
    emb_matrix = np.vstack(embeddings)
    dim = emb_matrix.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(emb_matrix)
    faiss.write_index(index, "../dataset/vector_index.faiss")

print("Vectors stored in a vector database!")