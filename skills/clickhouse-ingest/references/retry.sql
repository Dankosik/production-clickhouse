-- Plain MergeTree. One block per VALUES request for this small example.
CREATE TABLE retries (id UInt32) ENGINE=MergeTree ORDER BY id
SETTINGS non_replicated_deduplication_window=2;
INSERT INTO retries VALUES (1),(2);
INSERT INTO retries VALUES (1),(2);
SELECT count() FROM retries;
INSERT INTO retries VALUES (1);
INSERT INTO retries VALUES (2);
SELECT count() FROM retries;
INSERT INTO retries VALUES (3);
INSERT INTO retries VALUES (4);
INSERT INTO retries VALUES (1),(2);
SELECT count(), countIf(id=1) FROM retries;

CREATE TABLE buffered (id UInt32) ENGINE=MergeTree ORDER BY id;
INSERT INTO buffered SETTINGS async_insert=1, wait_for_async_insert=1 VALUES (5);
SELECT count() FROM buffered;
