# Databricks notebook source
# MAGIC %pip install sentence-transformers scikit-learn
# MAGIC
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)



# COMMAND ----------

vector_df = spark.table(
    "workspace.default.vector_chunks"
)

display(vector_df.limit(5))

# COMMAND ----------

vector_pd = vector_df.toPandas()

print(vector_pd.shape)

# COMMAND ----------

def retrieve_chunks(
    question,
    top_k=5
):

    question_embedding = model.encode(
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

question = "What PPE equipment should workers wear?"

results = retrieve_chunks(
    question,
    top_k=5
)

results[
    [
        "file_name",
        "chunk_id",
        "similarity_score"
    ]
]

# COMMAND ----------

print(
    results.iloc[0]["chunk_text"]
)

# COMMAND ----------

from datetime import datetime

audit_data = [
(
    "RUN005",
    "VECTOR_RETRIEVAL_TEST",
    1,
    datetime.now(),
    datetime.now(),
    "SUCCESS",
    None
)
]

from pyspark.sql.types import StructType, StructField, StringType, IntegerType, TimestampType

audit_schema = StructType([
    StructField("run_id", StringType()),
    StructField("pipeline_step", StringType()),
    StructField("records_processed", IntegerType()),
    StructField("start_time", TimestampType()),
    StructField("end_time", TimestampType()),
    StructField("status", StringType()),
    StructField("error_message", StringType())
])

audit_df = spark.createDataFrame(
    audit_data,
    audit_schema
)

audit_df.write \
    .mode("append") \
    .saveAsTable(
        "workspace.default.pipeline_audit"
    )