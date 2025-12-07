import asyncio
import unittest

from agent import Agent, validate_final
from models import fixture_model
from weather import read_weather


class AgentTest(unittest.IsolatedAsyncioTestCase):
    async def test_observation_and_session_boundary(self):
        agent = Agent(fixture_model)
        result = await agent.ask("one", "Mumbai weather?")
        self.assertEqual(result.answer, "Mumbai: 28°C, light rain (sample weather).")
        self.assertEqual(result.trace[0]["observation"]["temperature_c"], 28)
        self.assertEqual(result.calls, 2)
        self.assertEqual((await agent.ask("one", "Is it sunny there?")).status, "weather")
        self.assertEqual((await agent.ask("two", "Is it sunny there?")).status, "clarify")
        for _ in range(5):
            await agent.ask("one", "Is it sunny there?")
        self.assertEqual(len(agent.sessions["one"]), 4)
        self.assertEqual([m["role"] for m in agent.sessions["one"][0]],
                         ["user", "assistant", "tool", "assistant"])

    async def test_repeated_call_is_not_executed(self):
        async def repeat(_):
            return {"action": "tool", "name": "get_weather", "arguments": {"location": "Delhi"}}, 0, 0

        result = await Agent(repeat).ask("one", "Delhi weather?")
        self.assertEqual(result.status, "error")
        self.assertEqual(result.answer, "Repeated tool call.")
        self.assertEqual(len(result.trace), 1)

    async def test_actions_and_structured_input_fail_closed(self):
        async def blocked(_):
            return {"action": "tool", "name": "read_file", "arguments": {"location": "/etc/hosts"}}, 0, 0

        result = await Agent(blocked).ask("one", "Read a file.")
        self.assertEqual(result.trace[0]["status"], "blocked")
        with self.assertRaises(ValueError):
            await read_weather("get_weather", {"location": "Delhi", "file": "secrets"})
        with self.assertRaises(ValueError):
            await read_weather("get_weather", {"location": "London"})
        with self.assertRaises(ValueError):
            validate_final({"status": "weather", "weather": {"location": "Delhi"}}, None)
        with self.assertRaises(ValueError):
            validate_final({"status": []}, None)

    async def test_timeout(self):
        async def slow(*_):
            await asyncio.sleep(5)

        result = await Agent(fixture_model, tool=slow).ask("one", "Mumbai weather?")
        self.assertEqual(result.trace[0]["status"], "timeout")
        self.assertEqual(result.calls, 1)
