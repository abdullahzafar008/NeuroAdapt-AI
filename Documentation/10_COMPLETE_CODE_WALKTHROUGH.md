# COMPLETE CODE WALKTHROUGH

Follow a real click from App.start through tick, Meter.sample, checkpoint and end. Start inserts a live row. Tick skips work while paused. Sample compares held sets and increments counts. Checkpoint converts counts to rates. End stores the final vector and asks for a voluntary label.

In training, a copy of the selected columns is sent to lab.experiment. It filters missing rows before splitting. fit builds a pipeline for each classifier. The worker posts results and the UI saves them. compare reads recipes. explain refits the chosen recipe before replacing inputs one at a time. Review closeEvent for the shutdown order.

## Guided source reading

| Location | What to follow | What can go wrong |
|---|---|---|
| App.create_profile / open | An alias chooses one file, interrupted sessions become recovered, then preferences are applied. | A profile alias identifies a file. It does not authenticate a user. |
| App.privacy | Three checkboxes become three consent bits. Separate confirmation precedes writing the audit row. | Turning a sensor off makes later rows incomplete for some experiments. |
| App.start / checkpoint | Start creates an excluded live row. Checkpoint writes the vector and break duration. | Adding a live row to training before finalization would leak unfinished work. |
| App.tick | The UI polls a result queue and asks the meter for the next sample. | A clock gap can trigger automatic pause. |
| App.end / rate | End freezes counters, closes the live row and requests an optional rating. | Repeated ratings for one session would falsely increase sample size. |
| App.training / analysis | The worker receives copied data and communicates through the queue. | A worker must never update Qt widgets or the main SQLite connection directly. |
| App.compare | Each recipe has a version, training rows and metrics. | Retraining on a changed library could silently change the explanation. |
| App.closeEvent | Stop the timer before checkpointing and closing the database. | A timer callback after closure would write to a closed connection. |

### Trace a measurement in core.py

Suppose one minute passes, 90 presses are counted and nine are backspaces. The elapsed factor equals 60 / 60, so the rate is 90. The fraction equals 9 / 90 or 0.10. A disabled keyboard produces two missing values. If the keyboard is active with no presses, the rate is zero and the fraction is missing. This makes a reading session ineligible when backspace share is required. Try deselecting that feature and report the change in eligible sample size.

### Trace a prediction in lab.py

In the demonstration, the generator yields 120 rows. With five selected measures the training prefix ends at index 95. Indices 96 through 119 remain held out. Each method receives the same prefix. The classifier reports a three-entry vector. The explanation takes its largest component, substitutes the training median for one feature and recomputes that same component. A positive difference indicates that the observed value increased this score relative to that particular replacement. The method cannot distinguish causation from correlation.
