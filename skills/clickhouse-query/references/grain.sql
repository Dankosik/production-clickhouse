CREATE TABLE invoices (id UInt32, amount Int64, tags Array(String)) ENGINE=Memory;
INSERT INTO invoices VALUES (1,10,['red','gold']),(2,40,[]);
SELECT count(), sum(amount), count(m.hit) FROM invoices AS i
LEFT ALL JOIN (SELECT 1 AS id, number AS hit FROM numbers(2)) AS m
ON i.id=m.id SETTINGS join_use_nulls=1;
SELECT count(), sum(amount) FROM invoices ARRAY JOIN tags;
SELECT count(), sum(amount) FROM invoices LEFT ARRAY JOIN tags;
SELECT count(), sumOrNull(amount) FROM invoices WHERE id=3;
SELECT id, sum(amount) OVER (ORDER BY bucket) AS with_peers,
       sum(amount) OVER (ORDER BY bucket,id ROWS UNBOUNDED PRECEDING) AS running
FROM (SELECT *, toUInt8(0) AS bucket FROM invoices) ORDER BY id;

CREATE TABLE stats (d UInt8, people AggregateFunction(uniqExact, UInt64),
                    latency AggregateFunction(avg, UInt64))
ENGINE=AggregatingMergeTree ORDER BY d;
SYSTEM STOP MERGES stats;
INSERT INTO stats SELECT 1,uniqExactState(number),avgState(toUInt64(10)) FROM numbers(3);
INSERT INTO stats SELECT 2,uniqExactState(number),avgState(toUInt64(90)) FROM numbers(1);
SELECT sum(dau),avg(mean_ms) FROM
    (SELECT d,uniqExactMerge(people) AS dau,avgMerge(latency) AS mean_ms FROM stats GROUP BY d);
SELECT uniqExactMerge(people),avgMerge(latency) FROM stats;
SELECT argMax(v,seq), tupleElement(argMax(tuple(v),seq),1) FROM
    (SELECT number AS seq,if(number=0,5,NULL) AS v FROM numbers(2));
