"""Groq API client."""

from groq import Groq

from pogo_vault.config import get_config

config = get_config()

client = Groq(
    api_key=config.groq_api_key.get_secret_value(),
)

MODEL = config.groq_model