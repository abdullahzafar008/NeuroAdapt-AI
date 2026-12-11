# SYSTEM ARCHITECTURE

## Runtime
Qt owns the event loop, consent screens and SQLite connection. A timer calls Meter. A worker processes a copied dataset, sends messages through a queue and leaves database updates to the UI thread. Profiles use distinct files. No network listener is needed.

## Failure boundaries
The latest live row is checkpointed roughly once per second. A later launch marks it recovered and excludes it. Training recipes contain private numbers. Label edits invalidate the saved comparisons.
