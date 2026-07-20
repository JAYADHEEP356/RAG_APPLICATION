# Databricks notebook source
# MAGIC %pip install transformers accelerate torch sentence-transformers scikit-learn
# MAGIC
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

from transformers import pipeline

from sentence_transformers import SentenceTransformer

from sklearn.metrics.pairwise import cosine_similarity

import pandas as pd
import numpy as np


embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# COMMAND ----------

vector_df = spark.table(
    "workspace.default.vector_chunks"
)

vector_pd = vector_df.toPandas()

print(vector_pd.shape)

# COMMAND ----------

generator = pipeline(
    "text-generation",
    model="TinyLlama/TinyLlama-1.1B-Chat-v1.0"
)

# COMMAND ----------

def retrieve_chunks(
    question,
    top_k=3
):

    question_embedding = embedding_model.encode(
        question
    )

    similarities = []

    for idx, row in vector_pd.iterrows():

        score = cosine_similarity(
            [question_embedding],
            [row["embedding"]]
        )[0][0]

        similarities.append(score)

    vector_pd["similarity_score"] = similarities

    results = vector_pd.sort_values(
        by="similarity_score",
        ascending=False
    )

    return results.head(top_k)

# COMMAND ----------

def build_context(question):

    results = retrieve_chunks(
        question,
        top_k=3
    )

    context = "\n\n".join(
        results["chunk_text"].tolist()
    )

    return context

# COMMAND ----------

def ask_rag(question):

    results = retrieve_chunks(question, top_k=3)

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

    print(f"\nQuestion: {question}")
    print(f"\nAnswer: {answer}")
    print(f"\nSources: {', '.join(sources)}")

# COMMAND ----------

answer = ask_rag(
    "What PPE is required on construction sites?"
)

print(answer)

# COMMAND ----------

answer = ask_rag(
    "How should PPE be inspected and maintained?"
)

print(answer)



# COMMAND ----------

answer = ask_rag(
    "What actions should supervisors take after identifying hazards?"
)

print(answer)

# COMMAND ----------


answer = ask_rag(
    "What equipment is required for site visits?"
)

print(answer)