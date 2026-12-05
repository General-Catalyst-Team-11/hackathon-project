"""Serve an open-weight model on Modal with vLLM (OpenAI-compatible API).

Deploy:  LLM_API_KEY=... modal deploy engine/modal_serve.py
Endpoint: https://<workspace>--team11-llm-serve.modal.run/v1  (Bearer LLM_API_KEY)
"""
import os
import subprocess

import modal

MODEL = os.environ.get("LLM_MODEL", "Qwen/Qwen2.5-32B-Instruct-AWQ")
GPU = os.environ.get("LLM_GPU", "L40S")
PORT = 8000

image = (
    modal.Image.from_registry("nvidia/cuda:12.8.0-devel-ubuntu22.04", add_python="3.12")
    .entrypoint([])
    .uv_pip_install("vllm==0.10.1.1", "huggingface_hub[hf_transfer]==0.34.4")
    .env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "SERVED_MODEL": MODEL})
)

hf_cache = modal.Volume.from_name("team11-hf-cache", create_if_missing=True)
vllm_cache = modal.Volume.from_name("team11-vllm-cache", create_if_missing=True)

app = modal.App("team11-llm")


@app.function(
    image=image,
    gpu=GPU,
    scaledown_window=15 * 60,
    timeout=24 * 60 * 60,
    volumes={"/root/.cache/huggingface": hf_cache, "/root/.cache/vllm": vllm_cache},
    secrets=[modal.Secret.from_name("team11-llm-key")],
)
@modal.concurrent(max_inputs=16)
@modal.web_server(port=PORT, startup_timeout=20 * 60)
def serve():
    cmd = [
        "vllm", "serve", os.environ["SERVED_MODEL"],
        "--served-model-name", os.environ["SERVED_MODEL"], "extractor",
        "--host", "0.0.0.0", "--port", str(PORT),
        "--api-key", os.environ["LLM_API_KEY"],
        "--max-model-len", "16384",
        "--gpu-memory-utilization", "0.92",
    ]
    subprocess.Popen(cmd)
