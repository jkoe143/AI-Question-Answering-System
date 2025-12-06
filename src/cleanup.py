import os
import glob

for file in glob.glob("../dataset/*_chunks.txt"):
    os.remove(file)
    print(f"Removed: {file}")

for file in glob.glob("../dataset/*_embeddings.npy"):
    os.remove(file)
    print(f"Removed: {file}")

for file in glob.glob("../dataset/*.faiss"):
    os.remove(file)
    print(f"Removed: {file}")

print("\nCleanup complete!")