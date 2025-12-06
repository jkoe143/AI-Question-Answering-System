import faiss 
import numpy as np
from sentence_transformers import SentenceTransformer  
import os
from importlib.metadata import version
import openai
from openai import OpenAI

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
dataset_dir = "../dataset"
client = openai.OpenAI(api_key="gemini-key.txt")
INITIAL_PROMPT_PATH = "../initial_prompt.txt"

with open('../secret/gemini_key.txt', 'r') as file:
    gemini_key = file.read().rstrip()

client = OpenAI(
    api_key=gemini_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

def Gemini(client, input_string, prompt="You are a medical expert", model="gemini-2.0-flash"):
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
              "role": "system",
              "content": prompt
            },
            {
              "role": "user",
              "content": input_string
            }
        ],
        n=1
    )
    return response.choices[0].message.content

chunks = []
for filename in sorted(os.listdir(dataset_dir)):
    if filename.endswith("_chunks.txt"):
        with open(os.path.join(dataset_dir, filename), "r", encoding="utf-8") as f:
            chunks.extend(f.read().split("\n------\n"))

index = faiss.read_index("../dataset/vector_index.faiss") 

def search(query, k=3):
    q_emb = model.encode([query], convert_to_numpy=True, normalize_embeddings=True)
    scores, idxs = index.search(q_emb, k)
    results = []
    for rank, (i, s) in enumerate(zip(idxs[0], scores[0]), start=1):
        results.append({"rank": rank, "score": float(s), "chunk": chunks[i]})
    return results


if __name__ == "__main__":
    query = input("Enter your query: ")  
    
    hits = search(query, k=3)
    
    print(f"\nQuery: {query}")
    print("\nTop matches:")
    for h in hits:
        print(f"[{h['rank']}] score={h['score']:.3f}\n{h['chunk']}\n---")
    
    print("\nEnhance query using AI? (Yes/No): ", end="")
    choice = input().strip().lower()
    if choice == "yes":
        with open(INITIAL_PROMPT_PATH, 'r') as f:
            initial_prompt = f.read()
        
        context = "\n\n".join([h['chunk'] for h in hits])
        
        full_prompt = f"{initial_prompt}\n\nContext:\n{context}\n\nQuestion: {query}"
        
        answer = Gemini(client, full_prompt)
        print(f"\nAI-Enhanced Answer:\n{answer}")

