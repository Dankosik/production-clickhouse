-- Four pairs on the same ordered million records. Compare compressed streams.
CREATE TABLE samples (
    seq UInt32 CODEC(LZ4), seq_z UInt32 CODEC(Delta(4),ZSTD(1)),
    noise UInt32 CODEC(LZ4), noise_z UInt32 CODEC(Delta(4),ZSTD(1)),
    region String, region_lc LowCardinality(String),
    amount Int64, dec Decimal(18,2), amount_nullable Nullable(Int64)
) ENGINE=MergeTree ORDER BY seq SETTINGS min_rows_for_wide_part=0,min_bytes_for_wide_part=0;
INSERT INTO samples SELECT number, number, toUInt32(cityHash64(number)),
    toUInt32(cityHash64(number)), concat('r',toString(number%12)), concat('r',toString(number%12)),
    toInt64(number%10000), toDecimal64(number%10000,2)/100,
    if(number%100=0,NULL,toInt64(number%10000))
FROM numbers(1000000);
SELECT column, sum(column_data_compressed_bytes), sum(column_data_uncompressed_bytes)
FROM system.parts_columns WHERE active AND database='default' AND table='samples'
GROUP BY column ORDER BY column;
SELECT count(),count(amount_nullable),countIf(amount=0),sum(amount),sum(dec) FROM samples;
SELECT cohort,uniqExact(visitor) AS exact_count, uniqCombined64(visitor) AS approximate,
       round(abs(toFloat64(approximate)-exact_count)/exact_count,6) AS relative_error
FROM (SELECT arrayJoin([1000,100000,1000000]) AS cohort,number%cohort AS visitor FROM numbers(1000000))
GROUP BY cohort ORDER BY cohort;
