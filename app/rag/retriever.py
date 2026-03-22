import faiss
import numpy as np
import os
import pickle

# --------------------------------------------------
# Helper: create per-user storage paths
# --------------------------------------------------

def get_user_paths(username):
    base_dir = f"vector_store/{username}"
    os.makedirs(base_dir, exist_ok=True)

    index_path = os.path.join(base_dir, "faiss.index")
    docs_path = os.path.join(base_dir, "documents.pkl")

    return index_path, docs_path


# --------------------------------------------------
# Build and save FAISS index for a user
# --------------------------------------------------

def build_index(embeddings, docs, username):
    index_path, docs_path = get_user_paths(username)

    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    # Save index
    faiss.write_index(index, index_path)

    # Save documents
    with open(docs_path, "wb") as f:
        pickle.dump(docs, f)


# --------------------------------------------------
# Search user-specific FAISS index
# --------------------------------------------------

def search(query_embedding, username, k=3, threshold=0.3):
    index_path, docs_path = get_user_paths(username)

    # If user has no uploaded documents yet
    if not os.path.exists(index_path):
        return []

    # Load index
    index = faiss.read_index(index_path)

    # Load stored chunks
    with open(docs_path, "rb") as f:
        documents = pickle.load(f)

    D, I = index.search(query_embedding, k)

    results = []
    for idx, dist in zip(I[0], D[0]):
        score = 1 / (1 + dist)

        if score >= threshold:
            results.append({
                "text": documents[idx],
                "score": float(score)
            })

    return results