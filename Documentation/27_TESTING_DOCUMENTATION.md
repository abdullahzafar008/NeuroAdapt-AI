# TESTING DOCUMENTATION

Run RUN_TESTS.bat after SETUP.bat on a development machine. Fixtures use temporary profiles. Check Test-Reports/tests.log for errors as well as the final summary. Qt callbacks may log exceptions even while assertions pass. Inspect Screenshots after changing fonts. Test deployment on a second machine before redistribution.

RUN_TESTS.bat discovers both test modules. test_audit.py adds negative tests for consent, invalid CSV, overlapping participants, worker cancellation, responsive layouts, an abruptly terminated fixture process and independent metric recomputation. It mocks input state and native dialogs. No test authorizes physical input collection.
