# System views

## Architecture
```mermaid
flowchart LR
 Qt --> Meter
 Qt --> SQLite
 Qt --> Worker
 Worker --> Queue --> Qt
```

## Logical database relationships
```mermaid
flowchart TD
 Profile[One file per alias] --> settings
 Profile --> audit
 Profile --> sessions
 Profile --> tasks
 Profile --> runs
 sessions -. feature snapshot .-> runs
```

## Data flow
```mermaid
flowchart LR
 Consent --> Start --> Sampling --> Counters --> Aggregates --> Session
 Rating --> Session
 Session --> Export
```

## Training
```mermaid
flowchart LR
 Rows --> Eligibility --> Split
 Split --> Early --> Scaling --> Fit
 Split --> Later --> Score
 Fit --> Score --> Comparison
```
