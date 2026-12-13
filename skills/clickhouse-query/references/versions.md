# Which state belongs to this day?

Use [orders.sql](orders.sql) for a disposable example. One row is a delivered full image. One identity is an order in a single source. Add the source and tenant to every key when IDs can repeat. The business day comes from booking in Moscow. A delivery position bounds knowledge, while revision orders changes. A retry preserves the business payload even if its delivery envelope changes.

For A1=100 and B1=40, replay A1, replace A with A2=70, then deliver A1 late. Current amounts total 140, 140, 110, 110. Gross bookings stay at 140. A block sum yields 140, 240, 310, 410. The extra delivery belongs in the audit log. Its first incorrect effect is a new monetary contribution. An adjustment ledger would need one uniquely identified −30 and its agreed posting day.

For current state, restrict to a complete knowledge frontier first. Choose one entire image per identity in the authoritative order. Detect different images at equal order before publishing. If no valid tie rule exists, isolate the conflict. Arrival time cannot supply missing source authority. Scalar argMax can skip a winning NULL. A tuple preserves fields from one row including a nullable field. Reconstruct partial patches first. A missing field and an explicit clear carry different information.

Apply deletion and mutable group filters after selection. Test a move that empties the previous group, a cancellation, then a delayed older live image. Neither old group nor cancelled fact should return. Recompute both affected groups when the winning date, account or currency changes. A predicate may move earlier if invariant across all candidates.

On the same frozen input, block publication on conflicts. For original bookings also check missing_creations. With only A2 and B1, a sum of first versions silently shows 40. Mark that report incomplete. Even complete coverage of observed IDs cannot detect wholly absent orders. Check upstream coverage and any state needed from before retention. Reconstructing what was owed at a past cutoff does not prove what the dashboard actually showed. Preserve published generations or equivalent evidence.

For a restatement distinguish effective time from when the correction became known. Build half-open calendar bounds in the business zone before converting to storage time. Test midnight, fractional seconds and any offset transition. Never infer completeness from the newest event. For stored results carry the affected keys and cutoff into [repair](../../clickhouse-change/SKILL.md).
