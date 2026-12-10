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