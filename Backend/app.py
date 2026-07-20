from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from models import QuestionRequest

from rag_engine import (
    test_connection,
    ask_rag
)

# ==================================================
# FASTAPI
# ==================================================

app = FastAPI(
    title="Industrial Knowledge Assistant API",
    version="1.0.0"
)

# ==================================================
# CORS
# ==================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Later replace with React URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================================================
# ROOT
# ==================================================

@app.get("/")
def home():

    return {
        "status": "running",
        "application": "Industrial Knowledge Assistant API"
    }

# ==================================================
# TEST DATABRICKS
# ==================================================

@app.get("/test")
def test():

    result = test_connection()

    return {
        "status": "success",
        "databricks_result": str(result)
    }

# ==================================================
# RAG ENDPOINT
# ==================================================

@app.post("/ask")
def ask(request: QuestionRequest):

    try:

        result = ask_rag(
            request.question
        )

        return result

    except Exception as e:

        return {
            "question": request.question,
            "answer": f"Error: {str(e)}",
            "sources": []
        }