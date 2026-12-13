# Visibility and physical completion

Map old and new writers, positional inserts, SELECT *, view column names, data types, default evaluation, routing and materialization. A metadata change may leave old parts computing a value at read time. Test a populated old part, a new insert and a merged part against both client versions. Prefer an additive transition if old clients must overlap. A changed identity or sorting key may require a separate rebuilt table.

For small updates verify lightweight UPDATE prerequisites, patch visibility, extra read cost and feature status on the deployed version. For ALTER UPDATE or DELETE inspect affected parts and columns, available space, competing work, mutations_sync and per-replica system.mutations status including is_done and latest_fail_reason. Readers may see different stages. Cancellation does not restore completed work. Validate derived targets separately because mutations do not replay incremental views.

A delete mask can hide data before physical removal. TTL work can wait for merges. Check raw tables, projections, derived data, archives and replay sources against both retention and erasure requirements. Protect tombstones from stale resurrection. Do not recover data past an authorized erasure boundary.

Before destructive work prove that the claimed recovery source can restore the required grain and cut. A surviving sum cannot recover individual orders. If authorized backups, upstream records and trustworthy snapshots cannot close the gap, mark the period unknown, retain a last verified result if appropriate and give the owner the limited choices left.
