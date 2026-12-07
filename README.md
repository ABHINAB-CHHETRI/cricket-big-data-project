# Project Structure
1_ api ingestion and beonze layer.py — Initializes Unity Catalog storage, calls the CricAPI endpoint, saves the raw JSON file to a Volume, and loads the raw payload into the Bronze Delta table.

2_BronzetoSilverCleanMatchTable.py — Parses the nested JSON from the Bronze table, flattens team and score arrays, enforces schemas and data types, and writes the cleaned dataset to the Silver Delta table.

3_Golden_layer.py — Reads the Silver table and computes aggregated metrics across match formats, venues, team appearances, and overall summary KPIs.

Prerequisites
Databricks Workspace with Unity Catalog enabled

Databricks Cluster running a Python 3 / PySpark runtime

CricAPI Key from cricapi.com

# Pipeline Details
1. API Ingestion & Bronze Layer (1_ api ingestion and beonze layer.py)
Catalog & Storage Setup: Creates the workspace catalog, default schema, and Unity Catalog Volume /Volumes/workspace/default/cricket_api_project.

API Request: Fetches live match payloads from https://api.cricapi.com/v1/currentMatches using Python's requests library with HTTP error handling (raise_for_status()).

Raw File Archival: Writes the raw JSON response to /Volumes/workspace/default/cricket_api_project/current_matches_raw.json.

Bronze Delta Table: Saves the API URL, serialized JSON string (raw_json), and ingetion_time (current_timestamp()) to workspace.default.cricked_current_matches in overwrite mode.

2. Bronze to Silver Transformation (2_BronzetoSilverCleanMatchTable.py)
JSON Extraction: Reads raw_json from workspace.default.cricked_current_matches and extracts the data list of match objects.

# Flattening & Formatting:

Maps teams[0] and teams[1] to team_1 and team_2.

Formats score[0] and score[1] into readable score strings (<runs>/<wickets> in <overs> overs) as score_1 and score_2.

Extracts core attributes: match_id, match_name, match_type, status, venue, date_time_gmt, match_started, and match_ended.

Schema & Type Enforcement: Applies an explicit StructType schema, casts match_date to DateType, and adds a loaded_at timestamp column.

Silver Delta Table: Writes the cleaned records to workspace.default.cricked_current_matches_silver using overwrite mode with overwriteSchema enabled.

3. Gold Layer Analytics (3_Golden_layer.py)
Queries workspace.default.cricked_current_matches_silver to produce four analytical outputs:

Match Type Distribution: Aggregates total matches grouped by match_type.

Venue-Wise Match Count: Aggregates total matches grouped by venue.

Team Participation Count: Unions team_1 and team_2 into a single column to count total matches_played per team.

Overall Summary KPIs (Spark SQL): Calculates Total_matches, total_matche_types, and Total_venues.

# Setup & Execution
Import Notebooks: Import all three .py files into your Databricks Workspace.

Secure Your API Key: Replace the hardcoded api_key in Notebook 1 with Databricks Secrets before pushing to a repository:

Python
api_key = dbutils.secrets.get(scope="<your-scope>", key="<your-key>")
Run in Order: Attach the notebooks to a cluster and execute them sequentially:

1_ api ingestion and beonze layer.py

2_BronzetoSilverCleanMatchTable.py

3_Golden_layer.py
