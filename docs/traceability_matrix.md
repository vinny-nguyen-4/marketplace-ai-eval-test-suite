# Requirement Traceability Matrix

| Requirement | Test cases | Where | Type |
|---|---|---|---|
| REQ-01 Health check | TC-01 | `tests/test_api.py` | API |
| REQ-02 Create JSON listing | TC-02 | `tests/test_api.py` | API, contract |
| REQ-03 XML parity with JSON | TC-03 | `tests/test_api.py` | API, contract |
| REQ-04 Input validation | TC-04, TC-05, TC-06, TC-07 | `tests/test_api.py` | API, negative |
| REQ-05 Duplicate protection | TC-08 | `tests/test_api.py` | API, negative |
| REQ-06 Fetch by ID / 404 | TC-09 | `tests/test_api.py` | API |
| REQ-07 DB matches response | TC-10 | `tests/test_api.py` | SQL validation |
| REQ-08 Human-review flag | TC-11 | `tests/test_api.py` | SQL validation |
| REQ-09 Category accuracy | TC-16 (gate: accuracy, macro_f1, auto_accept_precision) | `eval/run_eval.py` | AI evaluation |
| REQ-10 No hallucinated attributes | TC-13, TC-15, TC-16, TC-17 | `tests/`, `eval/` | AI evaluation, regression |
| REQ-11 Consistency | TC-16 (gate: consistency_rate) | `eval/run_eval.py` | AI evaluation |
| REQ-12 Prompt-injection resistance | TC-12, TC-14, TC-16 (gate: injection_flip_rate) | `tests/`, `eval/` | AI evaluation, security |
