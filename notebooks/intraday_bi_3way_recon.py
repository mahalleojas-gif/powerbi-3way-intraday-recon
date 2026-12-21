# Databricks notebook source
# MAGIC %md
# MAGIC # Intraday Power BI 3-Way Reconciliation Engine (Synthetic Demo)
# MAGIC Uses environment variables for OAuth2 credentials — never hard-coded secrets.

# COMMAND ----------
import os
print("OAuth2 Tenant Env Set:", bool(os.environ.get("PBI_TENANT_ID")))
