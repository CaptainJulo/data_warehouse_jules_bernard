import os
from pathlib import Path

import dlt
import requests

@dlt.resource(name="tmdb_trending_movies", write_disposition="replace")
def tmdb_trending_movies(api_key: str, pages: int = 1):
    base_url = "https://api.themoviedb.org/3"
    endpoint = "/trending/movie/day"

    for page in range(1, pages + 1):
        r = requests.get(
            f"{base_url}{endpoint}",
            params={"api_key": api_key, "page": page},
            timeout=60
        )
        r.raise_for_status()
        payload = r.json()

        # TMDB renvoie une liste de films dans "results"
        yield payload.get("results", [])

if __name__ == "__main__":
    # Important pour que DLT trouve le dossier .dlt
    working_directory = Path(__file__).resolve().parent
    os.chdir(working_directory)

    # Lit le secret depuis .dlt/secrets.toml
    api_key = dlt.secrets["sources.tmdb.api_key"]

    pipeline = dlt.pipeline(
        pipeline_name="movies_tmdb",
        destination="snowflake",
        dataset_name="staging"
    )

    data = tmdb_trending_movies(api_key=api_key, pages=3)  # charge 3 pages pour tester
    load_info = pipeline.run(data, table_name="tmdb_trending_movies")
    print(load_info)