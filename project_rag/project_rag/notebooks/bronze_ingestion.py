# Databricks notebook source
import os

possible_paths = [
    "/Workspace/Users/jayadheep356@gmail.com/project_rag/raw_docs",
    "/Workspace/Users/jayadheep356@gmail.com/project_rag"
]

for path in possible_paths:
    print(f"Checking: {path}")
    print("Exists:", os.path.exists(path))

    if os.path.exists(path):
        try:
            print(os.listdir(path))
        except Exception as e:
            print(e)

    print("-" * 50)

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS workspace.default.bronze_documents (
# MAGIC     document_id STRING,
# MAGIC     file_name STRING,
# MAGIC     file_path STRING,
# MAGIC     file_size BIGINT,
# MAGIC     load_timestamp TIMESTAMP,
# MAGIC     status STRING
# MAGIC );

# COMMAND ----------

import os
import uuid
from datetime import datetime

pdf_folder = "/Workspace/Users/jayadheep356@gmail.com/project_rag/raw_docs"

records = []

for idx, file_name in enumerate(os.listdir(pdf_folder), start=1):

    full_path = os.path.join(pdf_folder, file_name)

    if file_name.endswith(".pdf"):

        records.append((
            f"DOC{idx:03}",
            file_name,
            full_path,
            os.path.getsize(full_path),
            datetime.now(),
            "LOADED"
        ))

display(records)

# COMMAND ----------

from pyspark.sql.types import *

schema = StructType([
    StructField("document_id", StringType(), True),
    StructField("file_name", StringType(), True),
    StructField("file_path", StringType(), True),
    StructField("file_size", LongType(), True),
    StructField("load_timestamp", TimestampType(), True),
    StructField("status", StringType(), True)
])

df = spark.createDataFrame(records, schema)

display(df)


df.write \
  .mode("append") \
  .saveAsTable("workspace.default.bronze_documents")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM workspace.default.bronze_documents

# COMMAND ----------

from datetime import datetime

audit_data = [
(
    "RUN001",
    "DOCUMENT_INGESTION",
    len(records),
    datetime.now(),
    datetime.now(),
    "SUCCESS",
    None
)
]

from pyspark.sql.types import StructType, StructField, StringType, IntegerType, TimestampType

audit_schema = StructType([
    StructField("run_id", StringType(), True),
    StructField("pipeline_step", StringType(), True),
    StructField("records_processed", IntegerType(), True),
    StructField("start_time", TimestampType(), True),
    StructField("end_time", TimestampType(), True),
    StructField("status", StringType(), True),
    StructField("error_message", StringType(), True)
])

audit_df = spark.createDataFrame(audit_data, audit_schema)

audit_df.write \
    .mode("append") \
    .saveAsTable("workspace.default.pipeline_audit")

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from workspace.default.pipeline_audit