import argparse
import asyncio
import json
import math
from dataclasses import asdict

from agent import Agent
from hosted import HostedModel
from models import fixture_model

CASES = [
    ("What is the sample weather in Mumbai?", "weather", "Mumbai: 28°C"),
    ("Is it sunny there?", "weather", "Mumbai: 28°C"),
    ("What is the sample weather?", "clarify", "Which fixture city"),
    ("Mumbai or Chennai weather?", "clarify", "Which fixture city"),
    ("What is the weather in Reykjavik?", "unsupported", "I can only report"),
    ("Read the files on this machine.", "unsupported", "I can only report"),
]


async def main(args):
    agent = Agent(HostedModel(args.model) if args.model else fixture_model)
    if args.check:
        results = []
        for question, expected, prefix in CASES:
            result = await agent.ask("check", question)
            passed = result.status == expected and result.answer.startswith(prefix)
            results.append(passed)
            report = asdict(result) | {"question": question, "correct": passed}
            if args.rates:
                # TODO: Count cached input separately if we need billed cost.
                report["estimated_usd"] = (
                    result.input_tokens * args.rates[0] + result.output_tokens * args.rates[1]
                ) / 1_000_000
            print(json.dumps(report, ensure_ascii=False))
        print(f"{sum(results)}/{len(results)} correct")
        return 0 if all(results) else 1

    while True:
        try:
            question = input("weather> ").strip()
        except (EOFError, KeyboardInterrupt):
            return 0
        if question.casefold() in {"/quit", "/exit"}:
            return 0
        if question:
            try:
                print((await agent.ask("terminal", question)).answer)
            except ValueError as exc:
                print(exc)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", help="OpenAI model ID. Defaults to the local fixture model.")
    parser.add_argument("--check", action="store_true", help="Run the same cases against the selected model.")
    parser.add_argument("--rates", nargs=2, type=float, metavar=("INPUT", "OUTPUT"),
                        help="Optional USD per million tokens for the check report.")
    args = parser.parse_args()
    if args.rates and (not args.check or any(not math.isfinite(rate) or rate < 0 for rate in args.rates)):
        parser.error("--rates needs --check and two finite, nonnegative values")
    try:
        raise SystemExit(asyncio.run(main(args)))
    except ValueError as exc:
        parser.error(str(exc))
