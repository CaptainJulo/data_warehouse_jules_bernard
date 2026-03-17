import os
from datetime import date, timedelta
from pathlib import Path

import dlt
import pandas as pd


# Load only rows matching yesterday (J-1).
@dlt.resource(write_disposition="replace")
def load_csv_resource_by_date(file_path: str, target_date: str, **kwargs):
    df = pd.read_csv(file_path, **kwargs)

    if "RELEASE_DATE_PARSED" not in df.columns:
        raise ValueError("Missing required column: RELEASE_DATE_PARSED")

    parsed_dates = pd.to_datetime(df["RELEASE_DATE_PARSED"], errors="coerce").dt.strftime("%Y-%m-%d")
    filtered_df = df[parsed_dates == target_date]

    print(f"Rows selected for {target_date}: {len(filtered_df)}")
    yield filtered_df


def get_yesterday_date() -> str:
    return (date.today() - timedelta(days=1)).isoformat()


if __name__ == "__main__":
    # DLT needs to run from the folder that contains .dlt
    working_directory = Path(__file__).resolve().parent
    project_root = working_directory.parent
    data_directory = project_root / "data"
    os.chdir(working_directory)

    target_date = get_yesterday_date()

    # Supports both Test_DLT_Date.csv and Test_DLT_Date file names.
    csv_candidates = [
        data_directory / "Test_DLT_Date.csv",
        data_directory / "Test_DLT_Date",
    ]
    csv_path = next((path for path in csv_candidates if path.exists()), None)

    if csv_path is None:
        raise FileNotFoundError(
            "Could not find Test_DLT_Date CSV in data/. Expected Test_DLT_Date.csv"
        )

    print(f"Target date used for filtering: {target_date}")
    data = load_csv_resource_by_date(csv_path, target_date=target_date)

    pipeline = dlt.pipeline(
        pipeline_name="movies_date_jminus1",
        destination="snowflake",
        dataset_name="staging",
    )

    load_info = pipeline.run(data, table_name="test_dlt_date")
    print(load_info)
