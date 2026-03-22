# 🧠 RAG Chatbot with FastAPI, FAISS, and MySQL

A production-ready Retrieval-Augmented Generation (RAG) chatbot built using **FastAPI**, **FAISS**, and **MySQL**, supporting user-specific documents, global FAQs, conversation memory, and multi-agent fallback to web search.

---

## 🚀 Features

- 🔐 JWT-based authentication (signup & login)
- 📄 Upload and query user-specific PDF documents
- 🌐 Global FAQ documents accessible to all users
- 🧠 Retrieval-Augmented Generation using vector search
- 🔁 Multi-agent pipeline:
  - User Documents → Global Documents → Web Search fallback

- 💬 Conversation memory using MySQL chat history
- 📊 Login and chat audit logging
- ⚡ Fast semantic search powered by FAISS
- 🧪 Fully testable via Swagger UI

---

## 🏗️ Tech Stack

- **Backend:** FastAPI
- **Vector Database:** FAISS
- **Database:** MySQL
- **Authentication:** JWT using PyJWT
- **Embeddings:** SentenceTransformers

---

## 📁 Project Structure

```
rag_chatbot/
│
├── app/
│   ├── main.py                # FastAPI entry point
│   ├── api/                   # Auth routes
│   ├── agents/                # Web search agent
│   ├── rag/                   # RAG pipeline (loader, embedder, retriever)
│   └── db/                    # MySQL connection & repositories
│
├── data/
│   └── pdfs/                  # Uploaded and global PDFs
│
├── vector_store/              # FAISS indexes
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/rag-chatbot-fastapi.git
cd rag-chatbot-fastapi
```

### 2. Create virtual environment

```bash
python -m venv venv
venv\Scripts\activate   # Windows
# or
source venv/bin/activate  # Linux/macOS
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🗄️ MySQL Database Setup

Create database:

```sql
CREATE DATABASE rag_chatbot;
USE rag_chatbot;
```

Tables are auto-created at startup.

Update your database credentials in:

```
app/db/mysql_db.py
```

---

## ▶️ Running the Application

Start the server:

```bash
uvicorn app.main:app --reload
```

Access Swagger UI:

```
http://127.0.0.1:8000/docs
```

---

## 🧪 API Usage Flow

1. **Signup**

```
POST /signup
```

2. **Login**

```
POST /login
```

3. **Upload PDF**

```
POST /upload_pdf
```

4. **Ask Questions**

```
POST /ask
```

5. **View Chat History**

```
GET /history
```

---

## 🔁 Multi-Agent Retrieval Flow

```
User Question
     │
     ▼
User Document Vector Search
     │
     ├── Found → Return Answer
     │
     ▼
Global FAQ Vector Search
     │
     ├── Found → Return Answer
     │
     ▼
Web Search Agent
     │
     ▼
Return Internet Answer
```

---

## 💬 Conversation Memory

The chatbot stores previous messages in MySQL and uses them to provide context-aware answers across multiple turns.

---

## 🔒 Authentication Flow

- Passwords are hashed before storage
- JWT tokens are issued on successful login
- Protected routes require `Bearer` token

---

## 📊 Database Tables

### users

```
id | username | password_hash | created_at
```

### login_logs

```
id | username | login_time | status
```

### chat_history

```
id | username | question | answer | source | created_at
```

---

## 📄 Document Handling

- User PDFs stored in:

```
data/pdfs/<username>/
```

- Global FAQ PDFs stored in:

```
data/pdfs/global/
```

---

## 📈 Future Improvements

- Source citation in responses
- Frontend chat interface
- Docker deployment
- Role-based access control

---

## 👨‍💻 Author

**Amol Kamble**

If you found this project useful, consider giving it a ⭐ on GitHub!

---

## 📜 License

This project is open-source and available under the MIT License.
