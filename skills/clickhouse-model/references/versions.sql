-- The partition changes but the sorting identity stays the same.
CREATE TABLE split_versions (id UInt32, rev UInt32, month UInt32, amount Int64)
ENGINE=ReplacingMergeTree(rev) PARTITION BY month ORDER BY id;
SYSTEM STOP MERGES split_versions;
INSERT INTO split_versions VALUES (7,1,1,100);
INSERT INTO split_versions VALUES (7,2,2,70);
SELECT sum(amount) FROM split_versions;
SELECT sum(amount) FROM split_versions FINAL
SETTINGS do_not_merge_across_partitions_select_final=0;
SELECT sum(amount) FROM split_versions FINAL
SETTINGS do_not_merge_across_partitions_select_final=1;
SELECT sum(current_amount) FROM
    (SELECT id, argMax(amount,rev) AS current_amount FROM split_versions GROUP BY id);

-- The sparse primary key is identical. The sorting key now prevents replacement.
CREATE TABLE moving_key AS split_versions ENGINE=ReplacingMergeTree(rev)
PRIMARY KEY id ORDER BY (id,month);
INSERT INTO moving_key SELECT * FROM split_versions;
SELECT sum(amount) FROM moving_key FINAL;
