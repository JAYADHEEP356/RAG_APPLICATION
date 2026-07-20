# Databricks notebook source
# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS workspace.default.document_registry (
# MAGIC     document_id STRING,
# MAGIC     file_name STRING,
# MAGIC     file_path STRING,
# MAGIC     load_timestamp TIMESTAMP,
# MAGIC     status STRING
# MAGIC );

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS workspace.default.pipeline_audit (
# MAGIC     run_id STRING,
# MAGIC     pipeline_step STRING,
# MAGIC     records_processed INT,
# MAGIC     start_time TIMESTAMP,
# MAGIC     end_time TIMESTAMP,
# MAGIC     status STRING,
# MAGIC     error_message STRING
# MAGIC );