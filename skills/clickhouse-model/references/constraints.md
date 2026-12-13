# Where can the rule be enforced?

Trace every writer, including imports, CDC, defaults and materialized targets. A column can satisfy a rule after parsing has already lost the distinction the business needed. Decide whether one bad fact rejects the batch, stays pending for repair or is excluded under an explicit contract.

| Rule | What to verify |
|---|---|
| A field is present and valid | Check [raw inputs](../../clickhouse-query/references/expressions.md), omitted fields, empty text, NULL, type conversion and defaults before the typed value. |
| A row satisfies a predicate | A CHECK on new inserts can reject a block. Spell out NULL policy explicitly. On the 26.3 lab a nullable x with CHECK x > 0 rejected NULL. Test other write and mutation paths separately. |
| A relationship always holds | ASSUME is an optimizer promise with no insertion check. A false promise can change query answers. Keep independent evidence for existing and future rows or omit it. |
| One event, one owner or one parent | A sparse PRIMARY KEY allows repeated IDs. Partition-local checks cannot arbitrate a global claim. Locate the authoritative writer, ordering rule and all paths able to bypass it. |

Add CHECK units > 0 after (1,−5). The old row remains. A new (1,7) can coexist with it. A new (2,−6) fails. Audit old rows on the same cut with explicit null handling and a predicate independent of any suspect optimizer assumption. Check constraints and settings on every writer during a rolling change.

For a child arriving before its parent, distinguish delayed reference data from a permanent orphan. Compare with the authoritative key set as of the right period. Preserve failed keys, revision and cause. Block only the affected scope when independence is proven. After repair reconcile corrected keys, counts and amounts with downstream results. Keep hard transactional invariants at an owner that can enforce them across concurrent writers.
