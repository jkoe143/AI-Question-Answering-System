import os
import numpy as np
import faiss
import json
from sentence_transformers import SentenceTransformer
from setup_db import connect_db

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
DATASET_DIR = "../dataset"

chunks = []
chunk_to_doc = []
index = None

def chunk_text(text):
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i+100])
        chunks.append(chunk)
        i += 60  
    return chunks

def upload_doc(title, filepath, curator_id):
    conn = connect_db()
    cur = conn.cursor()
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        cur.execute("INSERT INTO documents (title, doc_type, added_by, processed) VALUES (%s, 'txt', %s, FALSE) RETURNING id",
                   (title, curator_id))
        doc_id = cur.fetchone()[0]
        conn.commit()
        
        chunks = chunk_text(content)
        embeddings = model.encode(chunks, normalize_embeddings=True)
        
        with open(f"{DATASET_DIR}/doc_{doc_id}_chunks.txt", 'w', encoding='utf-8') as f:
            f.write("\n------\n".join(chunks))
        np.save(f"{DATASET_DIR}/doc_{doc_id}_embeddings.npy", embeddings)
        
        cur.execute("UPDATE documents SET processed = TRUE WHERE id = %s", (doc_id,))
        conn.commit()
        
        reload_index()
        print(f"Document uploaded: {title}")
    except Exception as e:
        conn.rollback()
        print(f"Upload error: {e}")
        raise  # Re-raise exception for Flask to handle
    finally:
        cur.close()
        conn.close()

def delete_document(doc_id, curator_id):
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id FROM documents WHERE id = %s AND added_by = %s", (doc_id, curator_id))
        if not cur.fetchone():
            print("Document not found or user has no permission")
            raise ValueError("Document not found or user has no permission")
        
        cur.execute("DELETE FROM documents WHERE id = %s", (doc_id,))
        conn.commit()
        
        for f_name in ['_chunks.txt', '_embeddings.npy']:
            filepath = f"{DATASET_DIR}/doc_{doc_id}{f_name}"
            if os.path.exists(filepath):
                os.remove(filepath)
        
        reload_index()
        print("Document deleted")
    except Exception as e:
        conn.rollback()
        print(f"Delete error: {e}")
        raise  # Re-raise exception for Flask to handle
    finally:
        cur.close()
        conn.close()

def get_documents():
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""SELECT d.id, d.title, u.username as added_by, d.added_at
                      FROM documents d JOIN users u ON d.added_by = u.id ORDER BY d.id""")
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def reload_index():
    global chunks, chunk_to_doc, index
    
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT id FROM documents WHERE processed = TRUE ORDER BY id")
    doc_ids = [row[0] for row in cur.fetchall()]
    cur.close()
    conn.close()
    
    if not doc_ids:
        chunks, chunk_to_doc, index = [], [], None
        if os.path.exists(f"{DATASET_DIR}/vector_index.faiss"):
            os.remove(f"{DATASET_DIR}/vector_index.faiss")
        if os.path.exists(f"{DATASET_DIR}/chunk_to_doc.json"):
            os.remove(f"{DATASET_DIR}/chunk_to_doc.json")
        return
    
    all_chunks, all_embeddings, all_mappings = [], [], []
    
    for doc_id in doc_ids:
        chunks_file = f"{DATASET_DIR}/doc_{doc_id}_chunks.txt"
        embeddings_file = f"{DATASET_DIR}/doc_{doc_id}_embeddings.npy"
        
        if os.path.exists(chunks_file) and os.path.exists(embeddings_file):
            with open(chunks_file, 'r', encoding='utf-8') as f:
                chunks = f.read().split("\n------\n")
            embeddings = np.load(embeddings_file)
            
            all_chunks.extend(chunks)
            all_embeddings.append(embeddings)
            all_mappings.extend([doc_id] * len(chunks))
    
    if all_embeddings:
        emb_matrix = np.vstack(all_embeddings)
        index = faiss.IndexFlatIP(emb_matrix.shape[1])
        index.add(emb_matrix)
        faiss.write_index(index, f"{DATASET_DIR}/vector_index.faiss")
        
        with open(f"{DATASET_DIR}/chunk_to_doc.json", 'w') as f:
            json.dump(all_mappings, f)
        
        chunks = all_chunks
        chunk_to_doc = all_mappings
        index = index
        print(f"Index reloaded: {len(doc_ids)} documents with {len(all_chunks)} chunks")

def load_on_startup():
    print("Loading documents...")
    reload_index()