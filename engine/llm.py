"""OpenAI-compatible client. Works with the Modal vLLM endpoint or any hosted fallback.

Env: LLM_BASE_URL (e.g. https://<ws>--team11-llm-serve.modal.run/v1), LLM_API_KEY, LLM_MODEL (default "extractor").
Modal Endpoint: LLM_BASE_URL=<service_url>/v1, LLM_API_KEY=<proxy token id>.<proxy token secret>, LLM_MODEL=<endpoint name>.
LLM_MAX_TOKENS overrides the output budget (strict-schema extraction can need more than 8000).
LLM_DISABLE_THINKING=1 turns off reasoning on Qwen3-style models, which otherwise spend the whole token budget thinking.
"""
import json
import os
import urllib.request


def client(timeout=900):
    from openai import OpenAI

    return OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ.get("LLM_API_KEY", "none"), timeout=timeout, max_retries=0)


def model_name():
    return os.environ.get("LLM_MODEL", "extractor")


def _chat_json_urllib(body, timeout):
    url = os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {os.environ.get('LLM_API_KEY', 'none')}",
    }
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.load(resp)
    choice = data["choices"][0]
    if choice.get("finish_reason") == "length":
        raise ValueError(f"output truncated at max_tokens={body['max_tokens']}; raise LLM_MAX_TOKENS")
    content = (choice.get("message") or {}).get("content")
    if not content:
        raise ValueError("Extraction returned no JSON content")
    return json.loads(content), data.get("model", body["model"])


def chat_json(system, user, schema=None, max_tokens=8000, timeout=900):
    """Make one request; provider errors are not retried or downgraded."""
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    max_tokens = int(os.environ.get("LLM_MAX_TOKENS", max_tokens))
    response_format = (
        {"type": "json_schema", "json_schema": {"name": "output", "schema": schema, "strict": True}}
        if schema is not None else {"type": "json_object"}
    )
    try:
        c = client(timeout=timeout)
    except ModuleNotFoundError:
        body = dict(model=model_name(), messages=messages, temperature=0, max_tokens=max_tokens, response_format=response_format)
        if os.environ.get("LLM_DISABLE_THINKING") == "1":
            body["chat_template_kwargs"] = {"enable_thinking": False}
        return _chat_json_urllib(body, timeout=timeout)
    kwargs = dict(model=model_name(), messages=messages, temperature=0, max_tokens=max_tokens)
    if os.environ.get("LLM_DISABLE_THINKING") == "1":
        kwargs["extra_body"] = {"chat_template_kwargs": {"enable_thinking": False}}
    r = c.chat.completions.create(response_format=response_format, **kwargs)
    if r.choices[0].finish_reason == "length":
        raise ValueError(f"output truncated at max_tokens={max_tokens}; raise LLM_MAX_TOKENS")
    if not r.choices[0].message.content:
        raise ValueError("Extraction returned no JSON content")
    return json.loads(r.choices[0].message.content), r.model
