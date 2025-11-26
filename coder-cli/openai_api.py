from __future__ import annotations
import openai
import config
import json

openai_api_client = None

def _init():
  global openai_api_client
  if openai_api_client is None:
    with open(config.CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
      c = json.load(f)
    openai_api_client = openai.OpenAI(base_url=c["base_url"], api_key=c["access_token"])

def get_models() -> list[str]:
    _init()
    items = openai_api_client.models.list()
    return [item.id for item in items.data]

__all__ = ["get_models"]