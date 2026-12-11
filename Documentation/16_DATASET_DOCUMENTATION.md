# DATASET DOCUMENTATION

CSV begins with source and includes the SQLite session columns described in guide 07. The x column is JSON in guide 15 order. Export preserves a label per session. To import, create an empty personal profile and use Dataset Manager. Use your own unmodified export. Duplicate IDs, invalid numbers and synthetic markers are rejected. A file label is not proof of provenance.

JSON snapshots capture session rows, not a full profile. Use Settings for full backup.

CSV imports also check for duplicate headers, repeated session fingerprints and vectors identical to the built-in demo. A fingerprint combines start time, elapsed duration and the five numeric measures. Across cohort files this detects overlapping sessions even when notes, labels or IDs differ. It cannot verify identity or detect every synthetic transformation. Spreadsheet-sensitive text is prefixed with an apostrophe on CSV export. Use a database backup for a faithful copy.
