import duckdb
con = duckdb.connect("warehouse.duckdb", read_only=True)

# Check 1: is facility_id + measure_id really unique?
con.sql("""
    SELECT facility_id, measure_id, COUNT(*) AS n
    FROM raw.timely_effective_care
    GROUP BY facility_id, measure_id
    HAVING COUNT(*) > 1
""").show()

# Check 2: which scores are NOT numbers, and how often?
con.sql("""
    SELECT score, COUNT(*) AS n
    FROM raw.timely_effective_care
    WHERE TRY_CAST(score AS DOUBLE) IS NULL
    GROUP BY score
    ORDER BY n DESC
""").show()

con.sql("""
    SELECT measure_id, measure_name, score, COUNT(*) AS n
    FROM raw.timely_effective_care
    WHERE score IN ('low', 'medium', 'high', 'very high')
    GROUP BY ALL
    ORDER BY measure_id, n DESC
""").show()

con.sql("DESCRIBE raw.timely_effective_care").show()

con.sql("""
    SELECT
        COUNT(*)                                          AS total_rows,
        COUNT(score_value)                                AS numeric_scores,
        COUNT(score_category)                             AS edv_categories,
        SUM(CASE WHEN is_not_available THEN 1 ELSE 0 END) AS not_available,
        COUNT(*) - COUNT(period_start)                    AS missing_start_dates
    FROM main.stg_timely_effective_care
""").show()