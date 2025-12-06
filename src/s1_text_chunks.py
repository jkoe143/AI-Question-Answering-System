import os

def chunk_text(text, max_words=100, overlap=40):
    words = text.split()
    chunks, i = [], 0
    while i < len(words):
        chunk = words[i:i + max_words]
        if not chunk:
            break
        chunks.append(" ".join(chunk))
        i += max_words - overlap
    return chunks

dataset_dir = "../dataset"
for filename in sorted(os.listdir(dataset_dir)):
    if filename.endswith(".txt") and not filename.endswith("_chunks.txt"):
        with open(os.path.join(dataset_dir, filename), "r", encoding="utf-8") as f:
            text = f.read()
        chunks = chunk_text(text)
        with open(f"../dataset/{filename}_chunks.txt", "w", encoding="utf-8") as f:
            f.write("\n------\n".join(chunks))

print("Textual dataset transformed into chunks!")
