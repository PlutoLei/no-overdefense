# Delete incremental sync records on disconnect

## What changed

Disconnecting a mail account now deletes the incremental sync records stored for it. The delete runs after the response is sent.

## Known limits

(to be written)

## Rollout

Revert to the previous image to roll back. No schema change.
