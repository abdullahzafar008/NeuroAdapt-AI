# DATABASE DOCUMENTATION

Each alias maps to one SQLite file. PRAGMA user_version is 1. A future version should migrate transactionally after a backup. Unsupported newer versions are rejected.

- settings stores key/value preferences, source and active version.
- audit records the time and three consent bits.
- sessions uses an increasing integer, local start time, activity, seconds, JSON measures, optional rating, notes, feedback, inclusion, state and paused seconds.
- tasks holds title and completion status. Notes are manual references.
- runs holds a title and JSON recipe. Dataset fingerprints link logically to feature and rating sequences. No relational session-to-run join is stored.

Use trusted backups only. Integrity and schema checks do not authenticate origin.

Database opens use schema version 1, secure deletion and trusted_schema disabled. Restore copies through a staging database and clears the previous sensor flags and exclusion list. Profile files remain unencrypted. File deletion is not secure erasure of backups or disk history.
