# Which price?

The agreed price belongs on the fact when the purchase fixes it. To reconstruct a historical label, use the dimension version valid at event time and, if required, known by the cutoff. Check interval boundaries, gaps and overlaps. A late sale can see a different value at insertion. A retroactive dimension edit needs an owner to find all affected facts and recompute their groups.

For today's label, join a unique current dimension at read time or refresh. A dictionary can suit repeated key lookups if the key is unambiguous and its reload lag, missing-key default, memory and per-node availability are acceptable. A many-to-many relation needs explicit multiplicity. For large joins check build-side size, filtering, algorithm, spill and shard locality.

In [refresh.sql](refresh.sql) two units at 10 give 20 everywhere. A new right-side price of 15 changes the live result to 30. A source mutation to quantity 3 followed by a manual refresh gives 45 for live and periodic. The incremental target still says 20. That may preserve an insertion-time observation but cannot answer the current-price question. Reproduce the actual contract before choosing which history to replace.
