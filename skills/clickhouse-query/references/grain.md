# Find the first change in multiplicity

[grain.sql](grain.sql) follows two invoices of 10 and 40. Two right matches for the first and none for the second give three rows and 60 under LEFT ALL. Track counts per identity alongside the measure. Preaggregate independent children to their parent when the result is per parent. SEMI or ANTI can express presence. ANY only works if any representative really suffices. DISTINCT on amount merges unrelated equal payments.

Check join_use_nulls, defaults and a reliable match flag. A WHERE predicate on right columns can discard unmatched rows. Validate temporal uniqueness at the instant used. ASOF on a start time still needs a policy for gaps, overlaps and equal starts. Verify local versus global match coverage on shards.

ARRAY JOIN gives two tagged rows and loses the empty invoice. LEFT ARRAY JOIN keeps a placeholder and still repeats the first amount. Align related arrays deliberately. Independent expansions can multiply each other. Decide whether to allocate, count once, or report only tag counts. A window preserves input multiplicity. RANGE includes peers. For a row-by-row balance supply a meaningful total order and explicit ROWS frame. Order the output separately.

An empty group, no row, NULL, measured zero and an unpublished period are different. Build a calendar spine only when the consumer expects it. Use a presence count or sumOrNull where absence matters. Expose denominators and zero policy. Check signed range and rounding before and after aggregation.

Across chunks merge compatible states or sufficient statistics. Three samples at 10 and one at 90 average 30. Two daily user sets of sizes 3 and 1 can contain just 3 people together. Use avgState/avgMerge or sum and count, and a distinct state across the whole period. Preserve parameters and input types. Scalar percentiles cannot usually be combined. Verify exact answers on the same cohorts, including small, skewed and threshold cases. Agree absolute error near zero and relative or rank error elsewhere before allowing approximation. Check memory, merge order and repeated partitions. A single measured error gives no bound.
