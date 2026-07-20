# Databricks notebook source
from pyspark.sql.functions import col


silver_df = spark.table(
    "workspace.default.silver_document_text"
)

display(silver_df.select(col("document_id")))

# COMMAND ----------

documents = silver_df.collect()

len(documents)

# COMMAND ----------

def create_chunks(
    text,
    chunk_size=1000,
    overlap=200
):
    
    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end]

        chunks.append(chunk)

        start += chunk_size - overlap

    return chunks

# COMMAND ----------

from datetime import datetime

chunk_records = []

for row in documents:

    chunks = create_chunks(
        row.extracted_text,
        chunk_size=1000,
        overlap=200
    )

    for chunk_num, chunk_text in enumerate(chunks, start=1):

        chunk_records.append(
            (
                f"{row.document_id}_CH{chunk_num:04}",
                row.document_id,
                row.file_name,
                chunk_num,
                chunk_text,
                len(chunk_text),
                datetime.now()
            )
        )

# COMMAND ----------

print(f"Total chunks: {len(chunk_records)}")

# COMMAND ----------

from pyspark.sql.types import *

schema = StructType([
    StructField("chunk_id", StringType()),
    StructField("document_id", StringType()),
    StructField("file_name", StringType()),
    StructField("chunk_number", IntegerType()),
    StructField("chunk_text", StringType()),
    StructField("chunk_length", IntegerType()),
    StructField("chunk_timestamp", TimestampType())
])

gold_df = spark.createDataFrame(
    chunk_records,
    schema
)

display(gold_df)

# COMMAND ----------

gold_df.write \
    .mode("overwrite") \
    .saveAsTable(
        "workspace.default.gold_document_chunks"
    )

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC file_name,
# MAGIC COUNT(*) as total_chunks
# MAGIC FROM workspace.default.gold_document_chunks
# MAGIC GROUP BY file_name
# MAGIC ORDER BY total_chunks DESC

# COMMAND ----------

from datetime import datetime

audit_data = [
(
    "RUN003",
    "DOCUMENT_CHUNKING",
    len(chunk_records),   # total chunks created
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
    .saveAsTable("workspace.default.pipeline_audit")

print("Chunking audit record inserted successfully.")