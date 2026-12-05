"""OpenAI-compatible client. Works with the Modal vLLM endpoint or any hosted fallback.

Env: LLM_BASE_URL (e.g. https://<ws>--team11-llm-serve.modal.run/v1), LLM_API_KEY, LLM_MODEL (default "extractor").
"""
import json
import os


def client():
    from openai import OpenAI

    return OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ.get("LLM_API_KEY", "none"), timeout=900, max_retries=2)


def model_name():
    return os.environ.get("LLM_MODEL", "extractor")


def chat_json(system, user, schema=None, max_tokens=8000):
    c = client()
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    kwargs = dict(model=model_name(), messages=messages, temperature=0, max_tokens=max_tokens)
    if schema is not None:
        try:
            r = c.chat.completions.create(
                response_format={"type": "json_schema", "json_schema": {"name": "output", "schema": schema, "strict": True}}, **kwargs)
            return json.loads(r.choices[0].message.content), r.model
        except Exception as e:  # provider without json_schema support
            print(f"json_schema request failed ({e}); retrying with json_object")
    r = c.chat.completions.create(response_format={"type": "json_object"}, **kwargs)
    return json.loads(r.choices[0].message.content), r.model
