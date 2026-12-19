
# QueryMind AI - Clarification Engine

## Purpose

The Clarification Manager resolves ambiguous
natural-language database questions before SQL generation.

## Workflow

1. User submits a question.
2. Question Analyzer identifies its intent.
3. Ambiguity Detector checks whether clarification is needed.
4. A session is created for ambiguous questions.
5. User selects a clarification option.
6. Clarification Manager retrieves the original question.
7. The selected option is mapped to a business metric.
8. A resolved question is returned for SQL generation.

## Supported Customer Metrics

- Revenue
- Order count
- Purchase frequency

## Supported Product Metrics

- Revenue
- Quantity sold
- Order count

## API Endpoints

| Method | Endpoint |
|---|---|
| POST | /api/v1/questions/analyze |
| POST | /api/v1/questions/clarify |

## Current Session Storage

In-memory Python dictionary.

## Future Improvement

Move session storage to PostgreSQL or Redis
to support persistence and multiple application workers.
