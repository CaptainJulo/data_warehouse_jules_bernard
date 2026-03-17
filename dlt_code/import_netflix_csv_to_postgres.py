from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine

# Chemins
project_root = Path(__file__).resolve().parent.parent
csv_path = project_root / "data" / "NetflixOriginals.csv"

# Connexion Postgres (Docker)
PG_USER = "dlt_user"
PG_PASSWORD = "dlt_pass"
PG_HOST = "localhost"
PG_PORT = 5432
PG_DB = "dlt_db"

engine = create_engine(
    f"postgresql+psycopg2://{PG_USER}:{PG_PASSWORD}@{PG_HOST}:{PG_PORT}/{PG_DB}"
)

print(f"CSV path: {csv_path}")
print("Lecture du CSV...")
df = pd.read_csv(csv_path, encoding="latin1")
print(f"OK: {len(df)} lignes lues")

print("Création du schéma staging si nécessaire...")
with engine.begin() as conn:
    conn.exec_driver_sql("CREATE SCHEMA IF NOT EXISTS staging;")

print("Chargement dans Postgres (staging.netflix_originals)...")
df.to_sql(
    "netflix_originals",
    engine,
    schema="staging",
    if_exists="replace",
    index=False
)

print("OK: CSV chargé dans staging.netflix_originals")
print(df.head())