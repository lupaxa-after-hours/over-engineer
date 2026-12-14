"""Optional AI providers. Procedural generation never calls them."""

from __future__ import annotations

import json
import urllib.request
from typing import Protocol

from .errors import AiError
from .model import Proposal

DEFAULT_OLLAMA = "http://127.0.0.1:11434"


class Provider(Protocol):
    """A local or remote model. Implementations must be asked before they run."""

    def complete(self, prompt: str) -> str:
        """Return model text for a prompt the caller has agreed to send."""
        raise NotImplementedError


class OllamaProvider:
    """Talk to a local Ollama server. Nothing is sent until ``complete`` is called."""

    def __init__(self, *, model: str = "llama3.2", endpoint: str = DEFAULT_OLLAMA, timeout: float = 30, temperature: float = 0.7) -> None:
        self.model = model
        self.endpoint = endpoint.rstrip("/")
        self.timeout = timeout
        self.temperature = temperature

    def complete(self, prompt: str) -> str:
        """Send one prompt to the configured endpoint."""
        payload = json.dumps({"model": self.model, "prompt": prompt, "stream": False, "options": {"temperature": self.temperature}}).encode()
        request = urllib.request.Request(f"{self.endpoint}/api/generate", data=payload, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = json.loads(response.read().decode())
        except Exception as exc:
            raise AiError(f"Ollama request failed: {exc}") from exc
        text = body.get("response")
        if not isinstance(text, str):
            raise AiError("Ollama returned no text")
        return text


def proposal_from_model(text: str) -> Proposal:
    """Accept model output only when it is a complete proposal object."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise AiError(f"model output was not JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise AiError("model output was not an object")
    try:
        proposal = Proposal.from_dict(data)
    except Exception as exc:
        raise AiError(f"model output did not match a proposal: {exc}") from exc
    proposal.fictional = True
    return proposal


def generation_prompt(problem: str, *, allow_project_data: bool, project_notes: str = "") -> str:
    """Build a prompt. Project notes are included only with explicit permission."""
    if project_notes and not allow_project_data:
        raise AiError("refusing to send project contents without explicit permission")
    notes = f"\nProject notes supplied by the operator:\n{project_notes}" if project_notes else ""
    return f"Return one JSON proposal for this problem. Label every cost as fictional.\nProblem: {problem}{notes}"
