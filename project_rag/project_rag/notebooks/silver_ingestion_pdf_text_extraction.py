# Databricks notebook source
# MAGIC %pip install pymupdf

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS workspace.default.silver_document_text (
# MAGIC     document_id STRING,
# MAGIC     file_name STRING,
# MAGIC     extracted_text STRING,
# MAGIC     extraction_timestamp TIMESTAMP
# MAGIC );

# COMMAND ----------

import os
import fitz
from datetime import datetime

pdf_path = "/Workspace/Users/jayadheep356@gmail.com/project_rag/raw_docs/SMALL-BUSINESS.pdf"

doc = fitz.open(pdf_path)

text = ""

for page in doc:
    text += page.get_text()

print(text[:3000])

# COMMAND ----------

pdf_folder = "/Workspace/Users/jayadheep356@gmail.com/project_rag/raw_docs"

records = []

for idx, file_name in enumerate(os.listdir(pdf_folder), start=1):

    if file_name.lower().endswith(".pdf"):

        file_path = os.path.join(pdf_folder, file_name)

        try:

            doc = fitz.open(file_path)

            full_text = ""

            for page in doc:
                full_text += page.get_text()

            records.append(
                (
                    f"DOC{idx:03}",
                    file_name,
                    full_text,
                    datetime.now()
                )
            )

            print(f"Processed: {file_name}")

        except Exception as e:

            print(f"Failed: {file_name}")
            print(str(e))

# COMMAND ----------

from pyspark.sql.types import *

schema = StructType([
    StructField("document_id", StringType(), True),
    StructField("file_name", StringType(), True),
    StructField("extracted_text", StringType(), True),
    StructField("extraction_timestamp", TimestampType(), True)
])

silver_df = spark.createDataFrame(records, schema)

display(silver_df)

silver_df.write \
    .mode("overwrite") \
    .saveAsTable("workspace.default.silver_document_text")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC     document_id,
# MAGIC     file_name,
# MAGIC     LENGTH(extracted_text) AS text_length
# MAGIC FROM workspace.default.silver_document_text

# COMMAND ----------

audit_data = [
(
    "RUN002",
    "PDF_TEXT_EXTRACTION",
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