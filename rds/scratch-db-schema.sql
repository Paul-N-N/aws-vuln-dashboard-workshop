-- Scratch database schema (anti-pattern demo)
-- Connect: psql -h <RDS_ENDPOINT> -U <master-user> -d scratchdb
-- NOTE: run "\c scratchdb" on its own line if switching databases in psql.

CREATE TABLE scratch_search_results (
    id SERIAL PRIMARY KEY,
    user_id TEXT,
    query_hash TEXT,
    result_json JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Anti-pattern: unbounded inserts, no TTL → disk pressure at scale.

-- Fix:
-- 1. Rate-limit scratch-table creation in application code.
-- 2. TTL cleanup: DELETE FROM scratch_search_results
--    WHERE created_at < NOW() - INTERVAL '24 hours';
-- 3. Index: CREATE INDEX idx_scratch_lookup
--    ON scratch_search_results(user_id, query_hash);
