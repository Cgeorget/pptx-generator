import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass
class AzureConfig:
    endpoint: str
    api_key: str
    deployment: str
    api_version: str = "2024-08-01-preview"


def load_azure_config() -> AzureConfig:
    load_dotenv()
    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT", "").rstrip("/")
    api_key = os.environ.get("AZURE_OPENAI_API_KEY", "")
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "")
    missing = [
        name
        for name, value in [
            ("AZURE_OPENAI_ENDPOINT", endpoint),
            ("AZURE_OPENAI_API_KEY", api_key),
            ("AZURE_OPENAI_DEPLOYMENT", deployment),
        ]
        if not value
    ]
    if missing:
        raise RuntimeError(
            "Missing required environment variables: " + ", ".join(missing)
        )
    return AzureConfig(endpoint=endpoint, api_key=api_key, deployment=deployment)
