-- Disposable database. One stream, immutable order day, one currency in minor units.
-- A version carries a full image. Version 1 is the booking. Conflicting images block publication.
CREATE TABLE deliveries (
    pos UInt64, id String, rev UInt64, booked_at DateTime64(3, 'UTC'),
    cents Int64, removed UInt8
) ENGINE=MergeTree ORDER BY (id, rev, pos);
SYSTEM STOP MERGES deliveries;

CREATE VIEW conflicts AS
SELECT id, rev FROM deliveries
GROUP BY id, rev HAVING uniqExact(tuple(booked_at, cents, removed)) > 1;

-- Require no conflicts for both reports. Also require no missing creations for booked.
-- These checks and the reads below share a frozen input in the example runner.
CREATE VIEW missing_creations AS
SELECT id FROM deliveries GROUP BY id HAVING countIf(rev=1)=0;

-- Apply any knowledge cutoff on pos here, before choosing a version.
CREATE VIEW current_orders AS
SELECT id, image.1 AS booked_at, image.2 AS cents, image.3 AS removed
FROM (
    SELECT id, argMax(tuple(booked_at, cents, removed), rev) AS image
    FROM deliveries GROUP BY id
);

CREATE VIEW daily AS
SELECT toDate(booked_at, 'Europe/Moscow') AS business_day, sum(cents) AS total
FROM current_orders WHERE removed = 0 GROUP BY business_day;

-- Gross bookings ever recorded, including subsequently cancelled orders.
-- This intermediate result can be incomplete. Check missing_creations before use.
CREATE VIEW booked AS
SELECT toDate(started, 'Europe/Moscow') AS business_day, sum(initial) AS total
FROM (
    SELECT DISTINCT id, booked_at AS started, cents AS initial
    FROM deliveries WHERE rev=1
) GROUP BY business_day;

-- Deliberately wrong for full images. Each arriving block adds its own revenue.
CREATE TABLE contributions (business_day Date, total Int64)
ENGINE=SummingMergeTree ORDER BY business_day;
CREATE MATERIALIZED VIEW additive TO contributions AS
SELECT toDate(booked_at, 'Europe/Moscow') AS business_day, sum(cents) AS total
FROM deliveries WHERE removed=0 GROUP BY business_day;
