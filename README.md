# NeuroAdapt AI
**A Computer That Learns How You Work**

A local Windows research preview for exploring whether aggregate interaction measures predict later self-reported workload. There are no human performance findings.

[Download for Windows x64](https://github.com/abdullahzafar008/NeuroAdapt-AI/releases/tag/v0.2.0) · [Run & train in Roman Urdu](RUN-AND-TRAIN.md) · [English manual](START-HERE.md) · [Audit report](FINAL_AUDIT_REPORT.md)

![Actual synthetic demonstration](Screenshots/Overview.png)

## Try it
1. Under **Releases → v0.2.0 → Assets**, download **NeuroAdapt-AI-Portable.exe**. The unsigned Windows build needs no separate Python installation. Verify the [SHA-256 digest](Test-Reports/SHA256.txt) before running.
2. Launch it and choose **Explore demonstration mode**. The demonstration database is separate from personal profiles.
3. Open **Model Training**, leave seed 42 and all five measures selected, then click **Run comparison**.
4. In **Model Comparison**, select a model and click **Explain latest session**. Save the PDF from **Reports**.

The demo fits six classifiers on 96 synthetic sessions and evaluates them on 24 later sessions. See the [training guide](Documentation/17_MODEL_TRAINING_GUIDE.md) for personal data requirements.

![Model comparison using synthetic data](Screenshots/Results.png)

## Study design
Does personal fitting improve future-session macro F1 over a pooled model? Does activity context add value? [Study protocol](Research/Protocol.md) and [diagrams](Research/Diagrams.md) cover the planned analysis. The single rating measures perceived demand. The tool cannot diagnose stress or judge work quality.

## Implementation
Python 3.12, PySide6, Windows input-state polling, SQLite, scikit-learn, XGBoost, ReportLab, PyInstaller and a .NET Framework launcher. No remote service. See [architecture](Documentation/04_SYSTEM_ARCHITECTURE.md), [dataset](Documentation/16_DATASET_DOCUMENTATION.md), [evaluation](Documentation/18_MODEL_EVALUATION_GUIDE.md) and [limitations](KNOWN_LIMITATIONS.md).

## Reproduce locally
On Windows x64 with Python 3.12 and the py launcher, extract the source archive and double-click **SETUP.bat**. After setup, **START.bat** launches the local source when no portable build exists. **RUN_TESTS.bat** runs the automated checks. **BUILD_WINDOWS.bat** generates the executables and requires the Windows .NET Framework 4 C# compiler. The EXEs are separate Release assets.

## Privacy
Session capture is opt-in. Keep private profiles, backups, exports and model data off public repositories. See [contribution guide](CONTRIBUTING.md) and [dependency inventory](THIRD_PARTY.md). Review redistribution requirements before publishing binaries.

## Next work
Validate counters on controlled devices, measure accessibility and overhead, add structured study enrollment and obtain approval for a prospective pilot.

## Audited preview 0.2
See [the audit and release evidence](FINAL_AUDIT_REPORT.md) for verified scope, hashes and open validation gates.
