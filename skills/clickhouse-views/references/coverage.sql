-- One certified manifest per source and day. Zero rows can be an explicit assertion.
-- This fixture tests presence and counts. Check identity and payload separately.
CREATE TABLE required (region String, day Date) ENGINE=Memory;
CREATE TABLE receipts (region String, day Date, expected UInt64) ENGINE=Memory;
CREATE TABLE visits (region String, day Date, visit_id UInt64) ENGINE=Memory;
INSERT INTO required VALUES ('east','2026-03-01'),('west','2026-03-01');
INSERT INTO receipts VALUES ('east','2026-03-01',2);
INSERT INTO visits VALUES ('east','2026-03-01',10),('east','2026-03-01',11);

CREATE VIEW blocked_periods AS
SELECT r.region AS region, r.day AS day
FROM required AS r
LEFT ALL JOIN
    (SELECT region, day, count() AS proofs, min(expected) AS n
     FROM receipts GROUP BY region, day) AS proof
    ON r.region=proof.region AND r.day=proof.day
LEFT ALL JOIN
    (SELECT region, day, count() AS rows_seen, uniqExact(visit_id) AS ids
     FROM visits GROUP BY region, day) AS observed
    ON r.region=observed.region AND r.day=observed.day
WHERE ifNull(proof.proofs,0)!=1
   OR ifNull(observed.rows_seen,0)!=proof.n
   OR ifNull(observed.ids,0)!=proof.n;

SELECT region FROM blocked_periods;
INSERT INTO receipts VALUES ('west','2026-03-01',0);
SELECT count() FROM blocked_periods;
INSERT INTO visits VALUES ('west','2026-03-01',12);
SELECT region FROM blocked_periods;
