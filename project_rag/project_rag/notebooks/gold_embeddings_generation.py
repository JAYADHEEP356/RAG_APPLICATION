# Databricks notebook source
# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS workspace.default.vector_chunks (
# MAGIC     chunk_id STRING,
# MAGIC     document_id STRING,
# MAGIC     file_name STRING,
# MAGIC     chunk_number INT,
# MAGIC     chunk_text STRING,
# MAGIC     embedding ARRAY<FLOAT>,
# MAGIC     embedding_dimension INT,
# MAGIC     embedding_timestamp TIMESTAMP
# MAGIC );
# MAGIC

# COMMAND ----------

# MAGIC %pip install sentence-transformers
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

from sentence_transformers import SentenceTransformer
from datetime import datetime

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# COMMAND ----------

gold_df = spark.table(
    "workspace.default.gold_document_chunks"
)

display(gold_df)

# COMMAND ----------

chunks = gold_df.collect()

print("Total Chunks:", len(chunks))

# COMMAND ----------

sample_text = chunks[0]["chunk_text"]

embedding = model.encode(sample_text)

print(type(embedding))
print(len(embedding))

# COMMAND ----------

embedding_records = []

for row in chunks:

    vector = model.encode(
        row["chunk_text"]
    ).tolist()

    embedding_records.append(
        (
            row["chunk_id"],
            row["document_id"],
            row["file_name"],
            row["chunk_number"],
            row["chunk_text"],
            vector,
            len(vector),
            datetime.now()
        )
    )


# COMMAND ----------

from pyspark.sql.types import *

schema = StructType([
    StructField("chunk_id", StringType()),
    StructField("document_id", StringType()),
    StructField("file_name", StringType()),
    StructField("chunk_number", IntegerType()),
    StructField("chunk_text", StringType()),
    StructField(
        "embedding",
        ArrayType(FloatType())
    ),
    StructField(
        "embedding_dimension",
        IntegerType()
    ),
    StructField(
        "embedding_timestamp",
        TimestampType()
    )
])

vector_df = spark.createDataFrame(
    embedding_records,
    schema
)

display(vector_df)

# COMMAND ----------

vector_df.write \
    .mode("overwrite") \
    .saveAsTable(
        "workspace.default.vector_chunks"
    )

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC chunk_id,
# MAGIC embedding_dimension
# MAGIC FROM workspace.default.vector_chunks
# MAGIC LIMIT 5

# COMMAND ----------

from datetime import datetime

audit_data = [
(
    "RUN004",
    "EMBEDDING_GENERATION",
    len(embedding_records),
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