"""Configuration and transient retry handling for the language model API."""

import json
import logging
import os
import time
from pathlib import Path
from types import SimpleNamespace

import streamlit as st
from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    InternalServerError,
    OpenAI,
    PermissionDeniedError,
    RateLimitError,
)


LOGGER = logging.getLogger(__name__)
load_dotenv(Path(__file__).parent / ".env")
TRANSIENT_ERRORS = (APIConnectionError, APITimeoutError, InternalServerError, RateLimitError)


def get_api_key() -> str | None:
    """Read a key from the environment or Streamlit secrets."""
    key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    if key and not key.lower().startswith(("replace-with-", "your-key", "paste-your-")):
        return key
    try:
        secret_key = st.secrets.get("LLM_API_KEY") or st.secrets.get("OPENAI_API_KEY")
        if secret_key and not secret_key.lower().startswith(("replace-with-", "your-key", "paste-your-")):
            return secret_key
    except Exception:
        return None
    return None


def get_model() -> str:
    return os.getenv("LLM_MODEL") or os.getenv("OPENAI_MODEL") or "gpt-6.2-sol"


def user_facing_error(error: Exception) -> str:
    """Return useful API guidance without exposing request details or secrets."""
    if isinstance(error, (AuthenticationError, PermissionDeniedError)):
        return "The provider rejected the API key or model access. Check LLM_API_KEY and LLM_MODEL in your private .env file."
    if isinstance(error, RateLimitError):
        return "The provider's usage limit was reached. Wait a little, then retry; your conversation is saved."
    if isinstance(error, (APIConnectionError, APITimeoutError)):
        return "The provider could not be reached. Check your internet connection and retry; your conversation is saved."
    if isinstance(error, BadRequestError):
        detail = ""
        body = getattr(error, "body", None)
        if isinstance(body, dict):
            payload = body.get("error", body)
            if isinstance(payload, dict):
                code = payload.get("code")
                message = payload.get("message")
                if isinstance(code, str) and code:
                    detail = f" ({code})"
                if isinstance(message, str) and message:
                    # Provider error messages normally contain the rejected parameter;
                    # redact any configured key defensively before showing the detail.
                    key = get_api_key()
                    safe_message = message.replace(key, "[hidden]") if key else message
                    detail += f": {safe_message[:240]}"
        return "The provider rejected the request" + detail + ". Check the model and request format, then retry."
    if isinstance(error, APIStatusError):
        if error.status_code >= 500:
            return "The provider is temporarily unavailable. Retry in a moment; your conversation is saved."
        body = getattr(error, "body", None)
        detail = ""
        if isinstance(body, dict):
            payload = body.get("error", body)
            if isinstance(payload, dict):
                code = payload.get("code")
                message = payload.get("message")
                if isinstance(code, str) and code:
                    detail = f" ({code})"
                if isinstance(message, str) and message:
                    key = get_api_key()
                    safe_message = message.replace(key, "[hidden]") if key else message
                    detail += f": {safe_message[:240]}"
        return f"The provider returned HTTP {error.status_code}{detail}. Check the provider response and retry."
    if isinstance(error, json.JSONDecodeError):
        return "The provider replied, but its evaluation could not be read as JSON. Retry the evaluation."
    if isinstance(error, ValueError):
        detail = str(error)
        key = get_api_key()
        if key:
            detail = detail.replace(key, "[hidden]")
        return f"The evaluation could not be validated: {detail[:240]}"
    return f"The evaluation failed ({type(error).__name__}). Retry; your conversation is saved."


def _client(api_key: str | None = None) -> OpenAI:
    key = api_key or get_api_key()
    if not key:
        raise ValueError("Language model API key is not configured.")
    base_url = os.getenv("LLM_BASE_URL") or os.getenv("OPENAI_BASE_URL")
    return OpenAI(api_key=key, base_url=base_url, max_retries=0, timeout=45.0)


def create_response(*, api_key: str | None = None, **parameters):
    """Call the configured provider and return a Responses-compatible output_text."""
    client = _client(api_key)
    base_url = os.getenv("LLM_BASE_URL") or os.getenv("OPENAI_BASE_URL") or ""
    provider = os.getenv("LLM_PROVIDER", "")

    if provider.lower() == "groq" or "groq.com" in base_url.lower():
        messages = []
        instructions = parameters.pop("instructions", None)
        if instructions:
            messages.append({"role": "system", "content": instructions})

        input_value = parameters.pop("input", "")
        if isinstance(input_value, str):
            messages.append({"role": "user", "content": input_value})
        else:
            messages.extend(input_value)

        if "max_output_tokens" in parameters:
            parameters["max_tokens"] = parameters.pop("max_output_tokens")

        text = parameters.pop("text", None)
        response_format = (text or {}).get("format")
        if response_format and response_format.get("type") == "json_schema":
            parameters["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": response_format.get("name", "structured_response"),
                    "strict": response_format.get("strict", True),
                    "schema": response_format["schema"],
                },
            }
        elif response_format:
            parameters["response_format"] = {"type": "json_object"}

        for attempt in range(3):
            try:
                response = client.chat.completions.create(model=get_model(), messages=messages, **parameters)
                content = response.choices[0].message.content or ""
                return SimpleNamespace(output_text=content)
            except TRANSIENT_ERRORS:
                LOGGER.warning("Transient LLM API failure (attempt %s of 3)", attempt + 1)
                if attempt == 2:
                    raise
                time.sleep(0.75 * (2 ** attempt))

    for attempt in range(3):
        try:
            return client.responses.create(model=get_model(), **parameters)
        except TRANSIENT_ERRORS:
            LOGGER.warning("Transient LLM API failure (attempt %s of 3)", attempt + 1)
            if attempt == 2:
                raise
            time.sleep(0.75 * (2 ** attempt))


def create_chat_response(*, api_key: str | None = None, messages: list, **parameters):
    """Call the Chat Completions API and retry transient errors up to two times."""
    client = _client(api_key)
    for attempt in range(3):
        try:
            response = client.chat.completions.create(model=get_model(), messages=messages, **parameters)
            return response.choices[0].message["content"]
        except TRANSIENT_ERRORS:
            LOGGER.warning("Transient LLM API failure (attempt %s of 3)", attempt + 1)
            if attempt == 2:
                raise
            time.sleep(0.75 * (2 ** attempt))
