-- End-to-end MERGE demo for DLT-loaded date-filtered data
-- Source table: movies.staging.test_dlt_date
-- Target table: movies.mart.test_dlt_date_curated

USE ROLE sysadmin;
USE WAREHOUSE dev_wh;
USE DATABASE movies;

-- 1) Create business schema and target table (empty clone of source structure)
CREATE SCHEMA IF NOT EXISTS movies.mart;

CREATE TABLE IF NOT EXISTS movies.mart.test_dlt_date_curated AS
SELECT *
FROM movies.staging.test_dlt_date
WHERE 1 = 0;

-- 2) MERGE all rows currently in staging.test_dlt_date
-- Date filtering is handled upstream by the DLT loader script.
MERGE INTO movies.mart.test_dlt_date_curated AS tgt
USING (
    SELECT *
    FROM movies.staging.test_dlt_date
) AS src
ON tgt.ID = src.ID

WHEN MATCHED THEN UPDATE ALL BY NAME
WHEN NOT MATCHED THEN INSERT ALL BY NAME;

-- 3) Quick checks
SELECT COUNT(*) AS src_total_rows
FROM movies.staging.test_dlt_date;

SELECT COUNT(*) AS tgt_total_rows
FROM movies.mart.test_dlt_date_curated;

SELECT *
FROM movies.mart.test_dlt_date_curated
ORDER BY TO_DATE(RELEASE_DATE_PARSED, 'YYYY-MM-DD') DESC;
