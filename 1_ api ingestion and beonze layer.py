# Databricks notebook source
# DBTITLE 1,import req libraries
import requests
import json
import pyspark
from pyspark.sql.functions import *
from pyspark.sql.types import *

# COMMAND ----------

# DBTITLE 1,create catalog schema and volume
spark.sql("CREATE CATALOG IF NOT EXISTS workspace")
spark.sql("create schema if not exists workspace.default")
spark.sql("CREATE VOLUME IF NOT EXISTS workspace.default.cricket_api_project")

base_path="/Volumes/workspace/default/cricket_api_project"

# COMMAND ----------

# DBTITLE 1,calling cricket api
api_key="ab40ab2d-3b30-4d2f-ad0c-c9312481c33a"
api_url = f"https://api.cricapi.com/v1/currentMatches?apikey={api_key}&offset=0"
response= requests.get(api_url)
response.raise_for_status()#raising error

api_data=response.json()#storing data
print(api_data.keys())

print(json.dumps(api_data,indent=2)[:2000])

# COMMAND ----------

# DBTITLE 1,save raw api data in volumes
raw_file_path=f"{base_path}/current_matches_raw.json"

with open(raw_file_path,"w") as file:
    json.dump(api_data,file)
print("raw API data saved")

# COMMAND ----------

# DBTITLE 1,CREATE BRONZE LAYER DATAFRAME/TABLE
bronze_data=[{
    "source_api":api_url,
    "raw_json":json.dumps(api_data),
    "ingetion_time":None
}]

bronze_schema=StructType([
    StructField("source_api",StringType(),True),
    StructField("raw_json",StringType(),True),
    StructField("ingetion_time",TimestampType(),True)
])

bronze_df=spark.createDataFrame(bronze_data,schema=bronze_schema)\
    .withColumn("ingetion_time",current_timestamp()) #ingetsion time added at current time stamp

display(bronze_df)


# COMMAND ----------

# DBTITLE 1,Save the bronze table
bronze_df.write\
    .format('delta')\
    .mode('overwrite')\
    .saveAsTable("workspace.default.cricked_current_matches")

print("bronze table created succesfully")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM workspace.default.cricked_current_matches

# COMMAND ----------

# MAGIC %md
# MAGIC