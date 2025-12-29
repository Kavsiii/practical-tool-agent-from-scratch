# Practical tool agent from scratch

Ask about sample weather in Bengaluru, Chennai, Mumbai, or New Delhi. The numbers come from the checked-in fixture and stay the same between runs.

~~~sh
uv run --python 3.12 python main.py
~~~

Try “What is the sample weather in Mumbai?” followed by “Is it sunny there?” Type `/quit` to leave. The terminal keeps the last four complete turns for the current session.

The runner sends one typed tool definition to the model. Python checks the tool name, arguments, and city before looking up the sample. A final weather answer must match the resulting observation. Repeated calls, extra lookups, and malformed answers stop the turn. The lookup has a one-second deadline.

## Compare models

The local fixture model uses rules and runs without credentials. To compare it with an OpenAI model that supports JSON mode, export `OPENAI_API_KEY` and run both commands.

~~~sh
uv run python main.py --check
uv run python main.py --check --model gpt-4.1-mini
uv run python -m unittest -v
~~~

The check prints a JSON record per case with the tool trace, model calls, input and output tokens, elapsed time, and whether the result matched the expected answer. Pass `--rates INPUT OUTPUT` with your model's USD prices per million tokens to include a cost estimate. The local model reports zero provider tokens. Hosted mode sends the question and bounded conversation to OpenAI.
