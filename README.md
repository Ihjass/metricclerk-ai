# Delivery Analytics AI

Ask business questions about food-delivery data using natural language, then inspect the calculated results and charts.

**Author:** Ihjass Thasbekha · Refactored from the Data Analysis Chatbot developed during the upGrad Generative AI course.

**Status:** Portfolio prototype. Offline analytics and validation verified; live LLM planning, multilingual generation and Plotly rendering require local integration testing.

## Problem

Delivery teams often need to investigate order volumes, traffic conditions, delivery times and operational trends. Writing Python for every question is inconvenient, but running arbitrary model-generated code is risky.

This application uses a bounded plan-and-execute workflow: the model proposes one to three structured analyses, a local validator rejects unknown fields and unsupported operations, and deterministic Pandas functions calculate aggregates. The result JSON is authoritative. An optional LLM explanation can present it in the language of the original question.

## Architecture

```mermaid
flowchart TD
    A[Permitted food-delivery CSV] --> B[Allowlisted columns and typed data]
    B --> C[Column schema]
    Q[User question] --> D[OpenAI or Gemini JSON planner]
    C --> D
    D --> E[Strict plan validation]
    E -->|Invalid or unsupported| X[Reject or explain limitation]
    E -->|Valid| F[Read-only Pandas aggregates]
    B --> F
    F --> G[Exact aggregate JSON]
    G --> H[Plotly chart]
    G --> I[Optional multilingual explanation]
```

Unlike the original LangChain Pandas agent with unrestricted Python REPL execution, this version does not execute generated Python or SQL. It is a constrained analytics workflow, not an unrestricted autonomous agent.

## Features

- Natural-language planning using a configurable Gemini or OpenAI model.
- Local, validated analytics over a configured CSV.
- Count, mean, sum, minimum, maximum and median.
- Category and numeric filters, grouping, sorting and limited results.
- Up to three independent analyses per question.
- Bar and line chart generation as local Plotly HTML.
- Optional multilingual explanation grounded in computed results.
- Offline plan mode with no API key.
- Clear unsupported-query and missing-data handling.
- Logs containing event counts and error types, not raw rows or API keys.
- Unit tests and GitHub Actions workflow.

## Technology stack

Python · Pandas · Pydantic · Plotly · OpenAI-compatible SDK · Gemini/OpenAI · python-dotenv · unittest

## Getting started (Windows)

Python 3.10 is a recommended starting environment; tests here ran under Python 3.12. Full dependency resolution on Windows must be checked.

```powershell
py -3.10 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

### 1. Run without an API

```powershell
python -m unittest discover -s tests -v
python project.py --plan examples/demo_plan.json
```

The first demo plan calculates average delivery time by city and counts orders in Coimbatore. The exact results from the 24-row fictional dataset are:

| City | Mean delivery time (minutes) | Orders |
| --- | ---: | ---: |
| Chennai | 37 | 8 |
| Coimbatore | 27 | 8 |
| Madurai | 23 | 8 |

If Plotly is installed, the first analysis writes a self-contained HTML bar chart under `output/`. Open the resulting file locally in your browser. Use `--no-chart` to run only the analytics.

### 2. Configure a provider

```powershell
Copy-Item .env.example .env
notepad .env
```

Select a provider and set its actual key locally. The suggested Gemini model is `gemini-3.1-flash-lite`; change it to a model available to your account. Do not commit the .env file.

```dotenv
LLM_PROVIDER=gemini
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.1-flash-lite
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
```

### 3. Ask natural-language questions

```powershell
python project.py --question "Show average delivery time by city as a bar chart."
python project.py --question "How many orders were placed in Coimbatore?"
python project.py --question "What was total revenue?"
python project.py --question "சென்னையின் சராசரி டெலிவரி நேரம் என்ன?"
```

The final Tamil example asks for Chennai's average delivery time. It should return 37 minutes using the fictional data. The revenue question should be unsupported because revenue is not present. These are integration test expectations, not observed live outputs.

Use `--no-explain` to save a second API call and see the exact result only. For repeated interactive questions, run `python project.py`. Each question is planned independently; conversation history and follow-up resolution are not implemented.

### 4. Bring your own permitted data

```powershell
python project.py --csv "C:\path\to\your-delivery-data.csv" --question "Average delivery time by vehicle type"
```

The loader only imports supported columns, such as `city_name`, `weather_conditions`, `road_traffic_density`, `type_of_order`, `type_of_vehicle`, `time_taken_in_mins`, `distance` and `delivery_person_ratings`. See `analytics/data.py` for the full allowlist. It drops IDs, addresses, coordinate columns and map responses. It does not infer distance units, revenue or other absent fields. It does not anonymize the retained data: category values, aggregates and small groups can still disclose sensitive or proprietary information. Only use data you have permission to process and, where applicable, send externally.

## Repository layout

```text
project.py                 CLI orchestration
analytics/
  data.py                  Allowlisted CSV ingestion
  plans.py                 JSON schema and semantic validation
  engine.py                Deterministic aggregate execution
  provider.py              LLM planning and optional explanation
  charts.py                Plotly chart output
examples/                  Synthetic data and offline plans
tests/                     Offline tests, mock LLM and chart check
docs/                      Security and evaluation notes
.github/workflows/         Proposed CI definition
requirements.txt           Candidate dependency ranges
.env.example               Credentials template
```

## Verification

- 23 offline tests passed in the preparation environment.
- One Plotly HTML rendering test was skipped because Plotly was unavailable there.
- The no-API demonstration actually reproduced the three city averages and the Coimbatore count.
- Live Gemini/OpenAI calls, multilingual generation, Windows dependencies and GitHub-hosted execution have not yet been verified.
- See [evaluation cases](examples/evaluation_cases.json) for the proposed smoke scenarios. No model accuracy or latency claims are made.

## Safety and privacy scope

The original prototype used unrestricted Python REPL execution and model-mediated topic validation. This refactor replaces the execution path with a strict allowlist. It does not port the original external moderation API, translation tool or Guardrails Hub classifier. Multilingual planning and optional explanation are model-mediated; schema validation does not verify semantic intent or explanation accuracy. The exact local result is presented separately.

The planner receives the question, supported column names/types and the plan schema, not raw rows. The optional explanation receives the question and aggregate results and may incur additional API charges. Turn it off with `--no-explain`. No public API, authentication, multi-tenant access control or production security guarantee is provided.

## Roadmap

1. Verify Windows dependency installation, Plotly rendering and live model calls.
2. Evaluate plan correctness using multilingual and adversarial held-out questions.
3. Add a larger set of deterministic metric definitions and verified narrative checks.
4. Add access-controlled API/UI, monitoring and privacy policies before deployment.

## Provenance

Originally built as a practical Generative AI course project. The original large CSV, logs, configuration and course documentation are deliberately excluded from this public-ready copy. The supplied demonstration CSV is newly generated synthetic data. Confirm rights to publish course-developed code before release. No licence is asserted pending rights confirmation.

[GitHub profile](https://github.com/Ihjass)
