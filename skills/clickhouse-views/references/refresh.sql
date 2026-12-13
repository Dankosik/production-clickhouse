CREATE TABLE prices (id UInt64, revision UInt64, price Int64)
ENGINE=MergeTree ORDER BY (id, revision);
CREATE TABLE sales (id UInt64, qty Int64) ENGINE=MergeTree ORDER BY id;
CREATE TABLE frozen (id UInt64, cost Int64) ENGINE=MergeTree ORDER BY id;
CREATE MATERIALIZED VIEW at_insert TO frozen AS
SELECT s.id AS id, s.qty*p.unit AS cost FROM sales AS s
INNER JOIN (SELECT id,argMax(price,revision) AS unit FROM prices GROUP BY id) AS p
ON s.id=p.id;
CREATE VIEW live AS
SELECT s.id AS id, s.qty*p.unit AS cost FROM sales AS s
INNER JOIN (SELECT id,argMax(price,revision) AS unit FROM prices GROUP BY id) AS p
ON s.id=p.id;
CREATE MATERIALIZED VIEW periodic REFRESH AFTER 1 DAY
ENGINE=MergeTree ORDER BY id AS SELECT * FROM live;
INSERT INTO prices VALUES (1,1,10);
INSERT INTO sales VALUES (1,2);
SYSTEM REFRESH VIEW periodic;
SYSTEM WAIT VIEW periodic;
SELECT (SELECT sum(cost) FROM frozen),(SELECT sum(cost) FROM live),(SELECT sum(cost) FROM periodic);
INSERT INTO prices VALUES (1,2,15);
SELECT (SELECT sum(cost) FROM frozen),(SELECT sum(cost) FROM live),(SELECT sum(cost) FROM periodic);
ALTER TABLE sales UPDATE qty=3 WHERE id=1 SETTINGS mutations_sync=1;
SYSTEM REFRESH VIEW periodic;
SYSTEM WAIT VIEW periodic;
SELECT (SELECT sum(cost) FROM frozen),(SELECT sum(cost) FROM live),(SELECT sum(cost) FROM periodic);
