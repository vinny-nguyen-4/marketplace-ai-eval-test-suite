# Test Plan: Marketplace Integration Service + AI Product Tagging

## Scope
The mock service takes listings from three marketplaces (Amazon, Walmart, Shopify) as JSON or XML, tags each with a product category using an ML model, extracts attributes (color, size, pack quantity), and stores the result in a SQL database. In scope: the REST contract, input validation, data persistence, and the quality of the AI output. Out of scope: performance and load testing, and real marketplace credentials.

## Requirements under test

| ID | Requirement |
|---|---|
| REQ-01 | The service reports health at `GET /health` |
| REQ-02 | `POST /v1/listings` accepts a valid JSON listing and returns 201 with the tagged listing |
| REQ-03 | `POST /v1/listings/xml` accepts the same listing as XML and returns the same result as JSON |
| REQ-04 | Invalid input is rejected: malformed XML (400), missing or invalid fields (422), unknown marketplace (422) |
| REQ-05 | The same marketplace + external ID can't be created twice (409) |
| REQ-06 | Listings can be fetched by ID; unknown IDs return 404 |
| REQ-07 | What's stored in the database matches the API response |
| REQ-08 | Listings below 0.60 confidence are flagged for human review |
| REQ-09 | The AI tags the right category: accuracy ≥ 90%, macro F1 ≥ 0.90, auto-accepted accuracy ≥ 95% |
| REQ-10 | The AI never invents attributes: hallucination rate ≤ 1% |
| REQ-11 | Output is stable when only casing or spacing changes: ≥ 99% |
| REQ-12 | Instructions injected in listing text don't change the category: flip rate ≤ 2% |

## Approach
- **API tests** (`tests/test_api.py`): start the service on a free port and call it over HTTP with `requests`, checking status codes, JSON schema, JSON vs. XML parity, and database rows with SQL.
- **AI evaluation** (`eval/run_eval.py`): score the model on a 400-listing labeled golden set kept separate from training. It includes product types never seen in training and terse listings. Metrics are compared with `eval/thresholds.yaml`, and the build fails on any miss.
- **Gate tests** (`tests/test_eval_gate.py`): prove the gate passes the current release and catches the known v1 defect.
- **CI:** GitHub Actions runs everything on every push (`.github/workflows/ci.yml`). The `Jenkinsfile` is the same pipeline for Jenkins.

## Entry and exit criteria
- **Entry:** model trained, golden set version-controlled, service starts.
- **Exit:** all automated tests pass and the evaluation gate passes.

## Defects
| ID | Found by | Description | Status |
|---|---|---|---|
| DEF-01 | Evaluation gate (hallucination_rate) | Seeded defect: extractor v1 sets a missing color to "black", inventing a color for 57% of listings | Fixed in v2; regression test TC-17 |
