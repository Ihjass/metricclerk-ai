# Evaluation plan

The included synthetic sample contains 24 fictional food-delivery records. The offline engine returns deterministic aggregate results, so the planner can be tested by comparing its execution output to independently defined expected values. The proposed cases in examples/evaluation_cases.json correspond to intuitive analytical questions and expected results; they are not a completed natural-language benchmark.

Record:
- Plan validity and operation/column correctness.
- Exact numeric result correctness (compare with reference values).
- Appropriate rejection/unsupported behavior.
- Chart type and ordering accuracy.
- Faithfulness of optional multilingual explanations against the result JSON.
- Request counts, latency, quota errors and token usage.

Separate planner failures from deterministic execution failures. Expand the held-out set before reporting percentages, especially for questions involving missing fields, ambiguous filters, invalid metrics, prompt injection, unsupported operations and translated queries.

The current CLI accepts one-off or independent repeated questions; it does not resolve follow-up pronouns or maintain conversational state.
