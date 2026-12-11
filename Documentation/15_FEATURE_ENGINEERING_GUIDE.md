# FEATURE ENGINEERING GUIDE

## Five ordered inputs
1. Keyboard presses × 60 / seconds, presses/min. Modifier keys count and short taps can disappear.
2. Backspace count / detected key presses. Undefined without presses. Editing is not necessarily a mistake.
3. Sum of Euclidean distances between sampled cursor positions × 60 / seconds, pixels/min. Scaling and sampling change distance.
4. Detected mouse button down transitions × 60 / seconds, clicks/min. Fast clicks may be missed.
5. Foreground handle changes × 60 / seconds, switches/min. Multiple windows can belong to one app.

Disabled measures are null. Only the aggregate vector persists. No title, coordinate trace or text is required.
