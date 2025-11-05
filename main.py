import asyncio

from agent import Agent
from models import fixture_model


async def main():
    agent = Agent(fixture_model)
    while True:
        try:
            question = input("weather> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.casefold() in {"/quit", "/exit"}:
            break
        if question:
            try:
                print((await agent.ask("terminal", question)).answer)
            except ValueError as exc:
                print(exc)


if __name__ == "__main__":
    asyncio.run(main())
