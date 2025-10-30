import json
import re
from pathlib import Path

WEATHER = json.loads(Path(__file__).with_name("weather.json").read_text())
ALIASES = {city.casefold(): city for city in WEATHER} | {"bangalore": "Bengaluru", "delhi": "New Delhi"}
TOOL = {
    "name": "get_weather",
    "arguments": {
        "type": "object",
        "properties": {"location": {"type": "string"}},
        "required": ["location"],
        "additionalProperties": False,
    },
}


def mentions(text):
    return list(dict.fromkeys(
        city for alias, city in ALIASES.items()
        if re.search(r"\b" + re.escape(alias) + r"\b", text, re.IGNORECASE)
    ))


async def read_weather(name, arguments):
    if name != TOOL["name"]:
        raise ValueError("Tool is outside the weather scope.")
    if not isinstance(arguments, dict) or set(arguments) != {"location"}:
        raise ValueError("Supply only the location argument.")
    location = arguments["location"]
    if not isinstance(location, str) or len(location) > 80:
        raise ValueError("Location must be a short string.")
    city = ALIASES.get(location.strip().casefold())
    if city is None:
        raise ValueError("Location is outside the weather fixture.")
    return {"location": city, **WEATHER[city]}
