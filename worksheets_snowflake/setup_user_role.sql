-- NOTE: keep user creation and password in a separate non-versioned file

-- 1) Create roles and user
USE ROLE USERADMIN;

CREATE ROLE IF NOT EXISTS movies_dlt_role;
CREATE ROLE IF NOT EXISTS movies_reader;

CREATE USER IF NOT EXISTS extract_loader
    PASSWORD = 'Lucasluc159753!'
    DEFAULT_ROLE = movies_dlt_role
    DEFAULT_WAREHOUSE = dev_wh;

-- Assign roles to users
GRANT ROLE movies_dlt_role TO USER extract_loader;
GRANT ROLE movies_dlt_role TO USER loup;
GRANT ROLE movies_reader TO USER loup;


-- 2) Grant privileges
USE ROLE SECURITYADMIN;

-- dlt loader role
GRANT USAGE ON WAREHOUSE dev_wh TO ROLE movies_dlt_role;
GRANT USAGE ON DATABASE movies TO ROLE movies_dlt_role;
GRANT USAGE ON SCHEMA movies.staging TO ROLE movies_dlt_role;
GRANT USAGE ON SCHEMA movies.mart TO ROLE movies_dlt_role;

GRANT CREATE TABLE ON SCHEMA movies.staging TO ROLE movies_dlt_role;
GRANT CREATE TABLE ON SCHEMA movies.mart TO ROLE movies_dlt_role;
GRANT INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA movies.staging TO ROLE movies_dlt_role;
GRANT INSERT, UPDATE, DELETE ON FUTURE TABLES IN SCHEMA movies.staging TO ROLE movies_dlt_role;
GRANT INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA movies.mart TO ROLE movies_dlt_role;
GRANT INSERT, UPDATE, DELETE ON FUTURE TABLES IN SCHEMA movies.mart TO ROLE movies_dlt_role;

-- reader role
GRANT USAGE ON WAREHOUSE dev_wh TO ROLE movies_reader;
GRANT USAGE ON DATABASE movies TO ROLE movies_reader;
GRANT USAGE ON SCHEMA movies.staging TO ROLE movies_reader;
GRANT USAGE ON SCHEMA movies.mart TO ROLE movies_reader;

GRANT SELECT ON ALL TABLES IN SCHEMA movies.staging TO ROLE movies_reader;
GRANT SELECT ON FUTURE TABLES IN SCHEMA movies.staging TO ROLE movies_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA movies.mart TO ROLE movies_reader;
GRANT SELECT ON FUTURE TABLES IN SCHEMA movies.mart TO ROLE movies_reader;


-- 3) Checks
SHOW GRANTS ON SCHEMA movies.staging;
SHOW FUTURE GRANTS IN SCHEMA movies.staging;
SHOW GRANTS ON SCHEMA movies.mart;
SHOW FUTURE GRANTS IN SCHEMA movies.mart;
SHOW GRANTS TO ROLE movies_dlt_role;
SHOW GRANTS TO ROLE movies_reader;
SHOW GRANTS TO USER extract_loader;
SHOW GRANTS TO USER loup;