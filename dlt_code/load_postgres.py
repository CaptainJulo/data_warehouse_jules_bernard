import os
from pathlib import Path
import dlt
import psycopg2
from psycopg2.extras import RealDictCursor

@dlt.resource(name="postgres_netflix_originals", write_disposition="replace")
def postgres_netflix_originals():
    cfg = dlt.secrets["sources.postgres"]

    conn = psycopg2.connect(
        host=cfg["host"],
        port=cfg.get("port", 5432),
        dbname=cfg["database"],
        user=cfg["username"],
        password=cfg["password"],
    )
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM staging.netflix_originals;")
            rows = cur.fetchall()
            yield rows
    finally:
        conn.close()

if __name__ == "__main__":
    working_directory = Path(__file__).resolve().parent
    os.chdir(working_directory)

    pipeline = dlt.pipeline(
        pipeline_name="movies_postgres",
        destination="snowflake",
        dataset_name="staging",
    )

    load_info = pipeline.run(postgres_netflix_originals(), table_name="netflix_originals_pg")
    print(load_info)