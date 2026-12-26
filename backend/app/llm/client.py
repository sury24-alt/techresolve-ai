"""Groq client. The only file that knows which LLM provider the app uses."""

import json
from functools import lru_cache
from typing import Any, TypeVar

from groq import BadRequestError, Groq, GroqError
from pydantic import BaseModel, ConfigDict, ValidationError

from app.config import settings


class LLMError(Exception):
    """The LLM is not configured, cannot be reached, or gave an unusable reply."""


class LLMOutput(BaseModel):
    """Parent of every reply format. Groq's strict mode forbids unknown and optional fields."""

    model_config = ConfigDict(extra="forbid")


Output = TypeVar("Output", bound=LLMOutput)


@lru_cache(maxsize=1)
def get_client() -> Groq:
    if not settings.groq_api_key:
        raise LLMError("GROQ_API_KEY is not set")
    # The client waits and retries by itself when Groq reports a rate limit.
    return Groq(api_key=settings.groq_api_key, timeout=30, max_retries=settings.groq_max_retries)


def complete(model: str, instructions: str, data: dict[str, Any], output: type[Output]) -> Output:
    """Ask the LLM to follow the instructions and reply in the given format.

    Untrusted text belongs in data and never in instructions. It is sent as JSON, so it
    cannot imitate the end of the data section.
    """
    request = {
        "model": model,
        "messages": [
            {"role": "system", "content": instructions},
            {"role": "user", "content": json.dumps(data, ensure_ascii=False)},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": output.__name__,
                "strict": True,
                "schema": output.model_json_schema(),
            },
        },
        "temperature": 0,
        "reasoning_effort": "low",
        # Includes hidden reasoning, so it is much more than the reply needs.
        "max_completion_tokens": 4000,
    }
    try:
        try:
            return send(request, output)
        except (BadRequestError, ValidationError):
            # Groq's strict mode sometimes produces nothing at all, also when asked again. So ask
            # for plain text in the same format. The reply is validated in both cases.
            del request["response_format"]
            request["messages"][0]["content"] += (
                "\nReply with only one JSON object that matches this JSON schema:\n"
                + json.dumps(output.model_json_schema())
            )
            return send(request, output)
    except (GroqError, ValidationError) as error:
        raise LLMError(f"{output.__name__} request failed: {type(error).__name__}") from error


def send(request: dict[str, Any], output: type[Output]) -> Output:
    response = get_client().chat.completions.create(**request)
    # Postgres cannot store NUL characters, so remove them here, once for every reply.
    content = (response.choices[0].message.content or "").replace("\\u0000", "")
    # A plain text reply can have words or a code block around the JSON.
    return output.model_validate_json(content[content.find("{") : content.rfind("}") + 1])
