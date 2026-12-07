# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# DBTITLE 1,importing
from pyspark.sql.functions import *

# COMMAND ----------

# DBTITLE 1,read silver layer
silver_df=spark.table('workspace.default.cricked_current_matches_silver')
display(silver_df)

# COMMAND ----------

# DBTITLE 1,Gold Analytics 1 : Match type distribution
gold_match_type_df = silver_df.groupBy('match_type').agg(count("*").alias("total_matches"))
display(gold_match_type_df)

# COMMAND ----------

# DBTITLE 1,Gold Analytics 1 :venue-wise match count
gold_venue_df = silver_df.groupBy('venue').agg(count("*").alias("total_matches"))
display(gold_venue_df)

# COMMAND ----------

# DBTITLE 1,Gold Analytics 1 :venue-wise match count
team_1_df = silver_df.select(col("team_1").alias("team"))
team_2_df = silver_df.select(col("team_2").alias("team"))

all_teams_df = team_1_df.union(team_2_df)
gold_team_df = all_teams_df.groupBy('team') \
    .agg(count('*').alias("matches_played"))

display(gold_team_df)

# COMMAND ----------

# DBTITLE 1,Final analytics
# Match Overview

display(spark.sql("""select count(*) as Total_matches,
count(distinct match_type) AS total_matche_types,
count(distinct venue) as Total_venues
FROM workspace.default.cricked_current_matches_silver"""))