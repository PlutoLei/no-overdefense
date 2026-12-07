# Notes for the PR description (facts)

Change: when a user disconnects their mail account, we now delete the incremental sync records we stored for it.

- The delete runs after the disconnect response is sent. It is best effort.
- A record is left behind in four cases: its partition has a materialization in flight; the delete query fails; the process stops before the delete runs; a sync that was already running stores a batch after the delete.
- Leftover records are removed the next time the user opens the app and the disconnect is repeated, or by the existing daily sweep once they are older than 7 days. So a leftover record lives for at most about 8 days.
- There is no lock between the delete and a resubmission of the same batch. We decided not to add one.
- Tested: unit tests for the four leftover cases; one manual run on the dev environment. Not tested: load, and the daily sweep on production-sized tables.
- Rollback: reverting to the previous image is safe. No schema change.
