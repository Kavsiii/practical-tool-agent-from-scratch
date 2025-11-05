import re

from weather import mentions


async def fixture_model(messages):
    last_user = max(i for i, message in enumerate(messages) if message["role"] == "user")
    current = messages[last_user:]
    if current[-1]["role"] == "tool":
        return {"action": "final", "status": "weather", "weather": current[-1]["content"]}, 0, 0

    question = current[0]["content"].casefold()
    cities = mentions(question)
    if not re.search(r"\b(weather|temperature|rain|sunny|forecast|hot|cold)\b", question):
        status = "unsupported"
    elif re.search(r"\b(tomorrow|forecast|next week|live|real.time)\b", question):
        status = "unsupported"
    elif len(cities) > 1:
        status = "clarify"
    else:
        if not cities and re.search(r"\b(there|same city)\b", question):
            cities = [
                message["content"]["location"] for message in reversed(messages[:last_user])
                if message["role"] == "tool"
            ][:1]
        if cities:
            return {"action": "tool", "name": "get_weather", "arguments": {"location": cities[0]}}, 0, 0
        status = "clarify" if re.search(r"\b(where|like|weather|temperature)\??$", question) else "unsupported"
    return {"action": "final", "status": status}, 0, 0
