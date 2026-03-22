from app.rag.pipeline import process_pdf, ask_question, process_existing_pdfs
from fastapi import FastAPI, UploadFile, File, Depends
import shutil
import os
from fastapi.security import OAuth2PasswordBearer
from app.api.routes_auth import router as auth_router
from app.agents.web_agent import search_web
from app.auth.jwt_handler import decode_token
from contextlib import asynccontextmanager
from app.db.chat_repo import save_message, get_user_history
from app.db.chat_repo import get_recent_messages
from app.db.mysql_db import init_db

# --------------------------------------------------
# Configuration
# --------------------------------------------------

GLOBAL_DIR = r"C:\TGen\pr1\data\pdfs\global"
UPLOAD_DIR = "data/pdfs"

os.makedirs(UPLOAD_DIR, exist_ok=True)

# --------------------------------------------------
# FastAPI lifespan (startup loader)
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Initializing database...")
    init_db()

    print("Loading existing user PDFs...")
    process_existing_pdfs()

    print("Loading global PDFs...")
    if os.path.exists(GLOBAL_DIR):
        for file in os.listdir(GLOBAL_DIR):
            if file.endswith(".pdf"):
                file_path = os.path.join(GLOBAL_DIR, file)
                process_pdf(file_path, "global")

    print("Startup loading complete")
    yield


app = FastAPI(lifespan=lifespan)

# --------------------------------------------------
# Authentication
# --------------------------------------------------

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="login",
    auto_error=False  # allows anonymous users
)

app.include_router(auth_router)

# --------------------------------------------------
# Home route
# --------------------------------------------------

@app.get("/")
def home():
    return {"message": "RAG chatbot running"}

# --------------------------------------------------
# Upload PDF (requires login)
# --------------------------------------------------

@app.post("/upload_pdf/")
async def upload_pdf(
    file: UploadFile = File(...),
    token: str = Depends(oauth2_scheme)
):
    if not token:
        return {"error": "Login required to upload PDF"}

    username = decode_token(token)

    user_dir = os.path.join(UPLOAD_DIR, username)
    os.makedirs(user_dir, exist_ok=True)

    file_path = os.path.join(user_dir, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    process_pdf(file_path, username)

    return {
        "filename": file.filename,
        "user": username,
        "status": "PDF uploaded and processed successfully"
    }

# --------------------------------------------------
# Ask question (anonymous + logged-in)
# --------------------------------------------------
@app.post("/ask/")
def ask(
    question: str,
    token: str | None = Depends(oauth2_scheme)
):
    try:
        username = None
        
        if token:
            username = decode_token(token)

        # ----------------------------------------
        # NEW: build conversation context
        # ----------------------------------------
        full_question = question

        if username:
            history = get_recent_messages(username, limit=3)

            context = ""
            for msg in history:
                context += f"User: {msg['question']}\n"
                context += f"Bot: {msg['answer']}\n"

            full_question = context + f"User: {question}"

        # ----------------------------------------
        # 1. Search user documents
        # ----------------------------------------
        if username:
            answer = ask_question(full_question, username)
            if answer:
                save_message(username, question, answer, "user_document")
                return {
                    "source": "user_document",
                    "answer": answer
                }

        # ----------------------------------------
        # 2. Search global documents
        # ----------------------------------------
        global_answer = ask_question(full_question, "global")
        if global_answer:
            save_message(
                username or "anonymous",
                question,
                global_answer,
                "global_document"
            )
            return {
                "source": "global_document",
                "answer": global_answer
            }

        # ----------------------------------------
        # 3. Web fallback
        # ----------------------------------------
        web_answer = search_web(question)

        save_message(
            username or "anonymous",
            question,
            web_answer,
            "internet"
        )

        return {
            "source": "internet",
            "answer": web_answer
        }

    except Exception as e:
        return {"error": str(e)}
# --------------------------------------------------
# View user chat history
# --------------------------------------------------

@app.get("/history/")
def history(token: str = Depends(oauth2_scheme)):
    if not token:
        return {"error": "Login required to view history"}

    username = decode_token(token)
    history_data = get_user_history(username)

    return {
        "user": username,
        "history": history_data
    }