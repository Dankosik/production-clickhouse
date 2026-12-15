# Does BEGIN solve this case?

Verify feature status, provider, server configuration, database and table engines, Keeper, session affinity and participating statements. The 26.3 lab rejects BEGIN TRANSACTION. Its experimental multi-statement path requires explicit enablement, coordination, an Atomic database and supported non-replicated MergeTree tables. Check mixed transactional and ordinary access on that exact build. A database named Atomic, a client batch and a connection pool each leave other questions open.

Where supported, keep the same session through commit or rollback, handle aborted work before release and resolve an ambiguous commit by durable identity. Otherwise an earlier successful statement can survive a later error. Reconcile what was accepted before [retrying](delivery.md). For a multi-step report, a sealed generation with one controlled publication point may be enough.
