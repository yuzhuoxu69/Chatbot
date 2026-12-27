"""Create an SDK client only on explicit opt-in. No module-level network activity."""
from .config import Settings


def create_client(settings: Settings, *, enable_live=False):
    if enable_live is not True:
        raise RuntimeError("Live access is disabled")
    if not settings.api_key or settings.model == "offline":
        raise RuntimeError("Missing API credentials or model configuration")
    from openai import OpenAI
    return OpenAI(api_key=settings.api_key.get_secret_value(), max_retries=0, timeout=30,
                  base_url="https://api.openai.com/v1")
