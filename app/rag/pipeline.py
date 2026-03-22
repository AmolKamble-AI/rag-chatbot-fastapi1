from .pdf_loader import load_pdf
from .embedder import create_embeddings, model
from .retriever import build_index, search
import numpy as np
import re
import os

def chunk_text(text, chunk_size=700):
    paragraphs = text.split("\n")
    chunks = []
    current_chunk = ""

    for para in paragraphs:
        if len(current_chunk) + len(para) <= chunk_size:
            current_chunk += para + " "
        else:
            chunks.append(current_chunk.strip())
            current_chunk = para + " "

    if current_chunk:
        chunks.append(current_chunk.strip())

    return chunks


def process_pdf(file_path, username):
    text = load_pdf(file_path)
    chunks = chunk_text(text)

    print("DEBUG chunks:", len(chunks))   # should be > 0

    embeddings = create_embeddings(chunks)
    build_index(embeddings, chunks, username)


def generate_answer(question, retrieved_docs):
    if not retrieved_docs:
        return "No relevant answer found."

    best_chunk = retrieved_docs[0]["text"]
    sentences = re.split(r'(?<=[.!?]) +', best_chunk)

    keywords = question.lower().split()
    relevant = [s for s in sentences if any(k in s.lower() for k in keywords)]

    if not relevant:
        relevant = sentences[:2]

    return " ".join(relevant)


def ask_question(question, username):
    query_embedding = model.encode([question])

    results = search(np.array(query_embedding), username, k=5)

    # If no chunks retrieved → RAG failed
    if not results:
        return None

    best_score = results[0]["score"]

    # If similarity too low → RAG failed
    if best_score < 0.45:
        return None

    return generate_answer(question, results)

def process_existing_pdfs():
    base_dir = "data/pdfs"

    if not os.path.exists(base_dir):
        return

    for username in os.listdir(base_dir):
        user_dir = os.path.join(base_dir, username)

        if not os.path.isdir(user_dir):
            continue

        for file in os.listdir(user_dir):
            if file.endswith(".pdf"):
                file_path = os.path.join(user_dir, file)
                process_pdf(file_path, username)
