"""Configuration and transient retry handling for the language model API."""

import logging
import os
import time
from pathlib import Path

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
        return "The provider rejected this request. Check that the configured model and endpoint support the Responses API."
    if isinstance(error, APIStatusError) and error.status_code >= 500:
        return "The provider is temporarily unavailable. Retry in a moment; your conversation is saved."
    return "The request could not be completed. Check the provider settings and retry; your conversation is saved."


def _client(api_key: str | None = None) -> OpenAI:
    key = api_key or get_api_key()
    if not key:
        raise ValueError("Language model API key is not configured.")
    base_url = os.getenv("LLM_BASE_URL") or os.getenv("OPENAI_BASE_URL")
    return OpenAI(api_key=key, base_url=base_url, max_retries=0, timeout=45.0)


def create_response(*, api_key: str | None = None, **parameters):
    """Call the Responses API and retry transient errors up to two times."""
    client = _client(api_key)
    for attempt in range(3):
        try:
            return client.responses.create(model=get_model(), **parameters)
        except TRANSIENT_ERRORS:
            LOGGER.warning("Transient LLM API failure (attempt %s of 3)", attempt + 1)
            if attempt == 2:
                raise
            time.sleep(0.75 * (2 ** attempt))
