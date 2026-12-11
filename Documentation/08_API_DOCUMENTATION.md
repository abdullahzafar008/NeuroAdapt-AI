# API DOCUMENTATION

There is no HTTP API. In Python call core.features(counts,seconds,flags) for five optional values. core.validate accepts dictionaries from personal CSV and returns insertion tuples. lab.experiment accepts ordered (vector,rating) pairs and column indices. It returns six recipes or raises ValueError for readiness failures. lab.explain takes a compatible recipe and a complete vector and returns display text. lab.cohort accepts one validated list per participant.
