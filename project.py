"""Conversational delivery analytics CLI with a local, read-only execution engine."""
import argparse
import json
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from analytics.data import load_data
from analytics.plans import parse_plan
from analytics.engine import execute
from analytics.provider import create_client, make_plan, explain
from analytics.charts import write_chart

LOG = logging.getLogger("delivery_analytics")


def main(argv=None):
    load_dotenv()
    parser = argparse.ArgumentParser(description="Ask questions about a food-delivery CSV.")
    parser.add_argument("--csv", type=Path, default=Path("examples/synthetic_deliveries.csv"))
    parser.add_argument("--question", action="append")
    parser.add_argument("--plan", type=Path, help="Execute a validated local JSON plan without an API.")
    parser.add_argument("--provider", choices=["gemini", "openai"],
                        default=os.getenv("LLM_PROVIDER", "gemini"))
    parser.add_argument("--model", default=None)
    parser.add_argument("--no-explain", action="store_true", help="Skip the optional second LLM call.")
    parser.add_argument("--no-chart", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    args = parser.parse_args(argv)

    if args.plan and args.question:
        parser.error("Use --plan or --question, not both.")
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    try:
        client, model = (None, None) if args.plan else create_client(args.provider)
        model = args.model or model
        frame = load_data(args.csv)
        LOG.info("Loaded %d rows and %d allowed columns", len(frame), len(frame.columns))
        chart_counter = 0

        def run(plan, question=None):
            nonlocal chart_counter
            result = execute(frame, plan)
            # The aggregate JSON is the authoritative numeric output.
            print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
            if not args.no_chart:
                for item in result["results"]:
                    if item["chart"] != "none" and item["rows"]:
                        chart_counter += 1
                        # Only the caller-supplied CLI directory controls file paths.
                        target = args.output_dir / f"chart_{chart_counter:03d}.html"
                        while target.exists():
                            chart_counter += 1
                            target = args.output_dir / f"chart_{chart_counter:03d}.html"
                        try:
                            path = write_chart(item, target)
                            if path:
                                print(f"Chart: {path}")
                        except Exception as exc:
                            LOG.warning("Chart generation failed (%s); exact results remain available.", type(exc).__name__)
            if client is not None and question and not args.no_explain:
                try:
                    print("\nLLM explanation (verify against the aggregate JSON):")
                    print(explain(client, model, question, result))
                except Exception as exc:
                    LOG.warning("Explanation unavailable (%s); exact results remain available.", type(exc).__name__)

        if args.plan:
            if args.plan.stat().st_size > 16_000:
                raise ValueError("Plan file too large.")
            run(parse_plan(args.plan.read_text(encoding="utf-8")))
        elif args.question:
            for question in args.question:
                run(make_plan(client, model, question, frame), question)
        else:
            print(f"Provider: {args.provider}, model: {model}. Enter a question, or blank to exit.")
            while True:
                try:
                    question = input("Question: ").strip()
                except EOFError:
                    break
                if not question:
                    break
                try:
                    run(make_plan(client, model, question, frame), question)
                except Exception as exc:
                    # Do not log provider error bodies, user questions or dataset contents.
                    LOG.warning("Question could not be processed (%s). Try a supported analytics request.", type(exc).__name__)
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        LOG.error("Request failed (%s). Check credentials, quota, data and plan.", type(exc).__name__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
