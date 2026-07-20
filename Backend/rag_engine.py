from databricks import sql
import pandas as pd

from config import (
    HOST,
    HTTP_PATH,
    TOKEN
)

from sentence_transformers import SentenceTransformer
from transformers import pipeline

from sklearn.metrics.pairwise import cosine_similarity

# ==================================================
# LOAD MODELS
# ==================================================

print("Loading embedding model...")

embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

print("Loading TinyLlama...")

generator = pipeline(
    "text-generation",
    model="TinyLlama/TinyLlama-1.1B-Chat-v1.0"
)

print("Models loaded successfully.")

# ==================================================
# CONNECTION
# ==================================================

def get_connection():

    return sql.connect(
        server_hostname=HOST,
        http_path=HTTP_PATH,
        access_token=TOKEN
    )

# ==================================================
# TEST CONNECTION
# ==================================================

def test_connection():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM workspace.default.vector_chunks
    """)

    result = cursor.fetchall()

    cursor.close()
    conn.close()

    return result

# ==================================================
# LOAD VECTOR DATA
# ==================================================

def get_all_vectors():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            chunk_id,
            file_name,
            chunk_text,
            embedding
        FROM workspace.default.vector_chunks
    """)

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return rows


def load_vector_dataframe():

    rows = get_all_vectors()

    return pd.DataFrame(
        rows,
        columns=[
            "chunk_id",
            "file_name",
            "chunk_text",
            "embedding"
        ]
    )

# ==================================================
# RETRIEVAL
# ==================================================

def retrieve_chunks(
    question,
    top_k=3
):

    df = load_vector_dataframe()

    question_embedding = embedding_model.encode(
        question
    )

    similarities = []

    for _, row in df.iterrows():

        score = cosine_similarity(
            [question_embedding],
            [row["embedding"]]
        )[0][0]

        similarities.append(score)

    df["similarity_score"] = similarities

    results = df.sort_values(
        by="similarity_score",
        ascending=False
    )

    return results.head(top_k)

# ==================================================
# CONTEXT
# ==================================================

def build_context(question):

    results = retrieve_chunks(
        question,
        top_k=3
    )

    context = "\n\n".join(
        results["chunk_text"].tolist()
    )

    return context

# ==================================================
# RAG
# ==================================================

def ask_rag(question):

    results = retrieve_chunks(
        question,
        top_k=3
    )

    context = "\n\n".join(
        results["chunk_text"].tolist()
    )

    sources = list(
        results["file_name"].unique()
    )

    prompt = f"""
Answer only using the context.

Context:
{context}

Question:
{question}

Answer:
"""

    response = generator(
        prompt,
        max_new_tokens=150,
        do_sample=False
    )

    answer = response[0]["generated_text"] \
        .replace(prompt, "") \
        .strip()

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }