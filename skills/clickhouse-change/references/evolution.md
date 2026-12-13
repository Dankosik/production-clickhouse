# Can old bytes still produce the right metric?

Keep event identity, source revision, encoding version and metric definition distinct. Map the oldest replayable input, current writer, reader during rollout and rollback reader. Test new writes on the old consumer and old payloads on the new one. Include defaults, positional columns, removed enum values, nulls, units, zones and partial updates.

A v1 amount of 7 whole units and a v2 amount of 700 cents are 1,400 cents together. Blind addition yields 707. Identify the version before converting, check range and rounding, and withhold unsupported versions from certification. Preserve original evidence through the authorized repair window. If history lacks a reliable discriminator, bound the unresolved period instead of guessing.

A new DEFAULT or materialized expression may be evaluated differently on old and newly written parts. Inspect stored values on old, new and merged parts before relying on a rewrite. Propagate changes to dimension history, dictionary refreshes and destination column mappings. Prove what the rollback reader does with writes made during overlap.

An aggregate state carries a function signature and parameters, yet compatible types can still implement different policies. States holding 140 under the old rule and 110 under the revised rule may merge to 250 for the same orders. Keep rule versions in grouping and sorting identity or separate generations. Check serialized state compatibility across deployed builds. Rebuild from facts when a state has discarded the needed distinction. Preserve the issued edition separately from a corrected reconstruction. Use [restart and cutover](restart.md) for a populated migration.
