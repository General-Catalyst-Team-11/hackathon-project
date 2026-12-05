"""OpenAI-compatible client. Works with the Modal vLLM endpoint or any hosted fallback.

Env: LLM_BASE_URL (e.g. https://<ws>--team11-llm-serve.modal.run/v1), LLM_API_KEY, LLM_MODEL (default "extractor").
Modal Endpoint: LLM_BASE_URL=<service_url>/v1, LLM_API_KEY=<proxy token id>.<proxy token secret>, LLM_MODEL=<endpoint name>.
LLM_MAX_TOKENS overrides the output budget (strict-schema extraction can need more than 8000).
LLM_DISABLE_THINKING=1 turns off reasoning on Qwen3-style models, which otherwise spend the whole token budget thinking.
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
    max_tokens = int(os.environ.get("LLM_MAX_TOKENS", max_tokens))
    kwargs = dict(model=model_name(), messages=messages, temperature=0, max_tokens=max_tokens)
    if os.environ.get("LLM_DISABLE_THINKING") == "1":
        kwargs["extra_body"] = {"chat_template_kwargs": {"enable_thinking": False}}
    if schema is not None:
        try:
            r = c.chat.completions.create(
                response_format={"type": "json_schema", "json_schema": {"name": "output", "schema": schema, "strict": True}}, **kwargs)
            if r.choices[0].finish_reason == "length":
                raise ValueError(f"output truncated at max_tokens={max_tokens}; raise LLM_MAX_TOKENS")
            return json.loads(r.choices[0].message.content), r.model
        except Exception as e:  # provider without json_schema support
            print(f"json_schema request failed ({e}); retrying with json_object")
    r = c.chat.completions.create(response_format={"type": "json_object"}, **kwargs)
    return json.loads(r.choices[0].message.content), r.model
