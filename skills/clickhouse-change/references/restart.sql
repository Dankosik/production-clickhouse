-- Immutable event log. pos is a unique committed source offset in a single stream.
-- fenced history ends at 4. No writes in the capture setup interval.
CREATE TABLE ledger (pos UInt64, day Date, account String, cents Int64)
ENGINE=MergeTree ORDER BY pos;
INSERT INTO ledger VALUES
    (1,'2026-03-01','A',40),(2,'2026-03-01','B',40),
    (3,'2026-03-02','A',9),(4,'2026-03-02','B',5);

-- Keep a source identity per fact in the shadow until reconciliation.
CREATE TABLE shadow AS ledger ENGINE=MergeTree PARTITION BY intDiv(pos-1,2) ORDER BY pos;
CREATE TABLE stage AS shadow;
CREATE MATERIALIZED VIEW capture TO shadow AS
SELECT pos, day, account, cents FROM ledger WHERE pos > 4;
CREATE VIEW report_v2 AS
SELECT day, account, sum(cents) AS total FROM shadow GROUP BY day, account;
CREATE VIEW report_v1 AS
SELECT day, account, sum(cents) AS total FROM ledger GROUP BY day, account;
CREATE VIEW reader AS SELECT * FROM report_v1;

-- Closed historical chunks only. Never replace a live partition.
-- Parameterized with a batch number by the example runner.
-- CHUNK
TRUNCATE TABLE stage;
INSERT INTO stage SELECT * FROM ledger WHERE pos BETWEEN {lo} AND {hi};
ALTER TABLE shadow REPLACE PARTITION {batch} FROM stage;
