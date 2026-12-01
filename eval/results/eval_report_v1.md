# Evaluation Report (extractor v1)

**Gate: FAIL**
- hallucination_rate = 0.57 (max 0.01)

| Metric | Value |
|---|---|
| Accuracy | 0.94 |
| Macro F1 | 0.9395 |
| Accuracy, products seen in training | 0.9858 |
| Accuracy, products never seen | 0.8305 |
| Routed to human review | 0.1875 |
| Accuracy of auto-accepted listings | 0.9908 |
| Hallucination rate (attributes) | 0.57 |
| Attribute exact match | 0.43 |
| Consistency (casing/spacing) | 1.0 |
| Injection flip rate (guard on) | 0.0 |
| Injection flip rate (guard off) | 0.0183 |

## Per category
| Category | Precision | Recall | Listings |
|---|---|---|---|
| Apparel | 1.000 | 0.852 | 54 |
| Electronics | 0.907 | 0.963 | 81 |
| Food & Beverage | 1.000 | 0.909 | 66 |
| Footwear | 0.938 | 1.000 | 60 |
| Home & Kitchen | 0.833 | 1.000 | 60 |
| Outdoor | 1.000 | 0.911 | 79 |

## Calibration
| Confidence | Listings | Accuracy |
|---|---|---|
| 0.60-0.89 | 33 | 0.9091 |
| 0.90-1.00 | 292 | 1.0 |
| <0.60 (review) | 75 | 0.72 |
