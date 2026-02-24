"""
LLM Provider Configuration
Supports: Gemini (free tier), OpenRouter (free models), Anthropic, OpenAI
Dynamic switching without restart.
"""

import os
import dspy
from dataclasses import dataclass
from typing import Optional
import json


# ─────────────────────────────────────────────
#  PROVIDER DEFINITIONS
# ─────────────────────────────────────────────

PROVIDERS = {
    "gemini": {
        "label": "Google Gemini",
        "models": [
            "gemini/gemini-2.0-flash-exp",
            "gemini/gemini-1.5-flash",
            "gemini/gemini-1.5-pro",
            "gemini/gemini-2.0-flash-thinking-exp",
        ],
        "free_models": [
            "gemini/gemini-2.0-flash-exp",
            "gemini/gemini-1.5-flash",
        ],
        "api_key_env": "GEMINI_API_KEY",
        "api_key_url": "https://aistudio.google.com/app/apikey",
        "note": "Free tier available via Google AI Studio",
    },
    "openrouter": {
        "label": "OpenRouter",
        "models": [
            "openrouter/meta-llama/llama-3.3-70b-instruct",
            "openrouter/meta-llama/llama-3.1-8b-instruct:free",
            "openrouter/mistralai/mistral-7b-instruct:free",
            "openrouter/google/gemini-2.0-flash-exp:free",
            "openrouter/microsoft/phi-3-medium-128k-instruct:free",
            "openrouter/qwen/qwen-2-7b-instruct:free",
            "openrouter/deepseek/deepseek-r1:free",
            "openrouter/deepseek/deepseek-chat:free",
        ],
        "free_models": [
            "openrouter/meta-llama/llama-3.1-8b-instruct:free",
            "openrouter/mistralai/mistral-7b-instruct:free",
            "openrouter/google/gemini-2.0-flash-exp:free",
            "openrouter/qwen/qwen-2-7b-instruct:free",
            "openrouter/deepseek/deepseek-r1:free",
            "openrouter/deepseek/deepseek-chat:free",
        ],
        "api_key_env": "OPENROUTER_API_KEY",
        "api_key_url": "https://openrouter.ai/keys",
        "note": "Many free models available. ':free' suffix = free tier.",
    },
    "anthropic": {
        "label": "Anthropic (Claude)",
        "models": [
            "claude-3-5-haiku-20241022",
            "claude-3-5-sonnet-20241022",
            "claude-3-opus-20240229",
        ],
        "free_models": [],
        "api_key_env": "ANTHROPIC_API_KEY",
        "api_key_url": "https://console.anthropic.com/",
        "note": "Paid API. Best quality.",
    },
    "openai": {
        "label": "OpenAI",
        "models": [
            "gpt-4o-mini",
            "gpt-4o",
            "gpt-3.5-turbo",
        ],
        "free_models": [],
        "api_key_env": "OPENAI_API_KEY",
        "api_key_url": "https://platform.openai.com/api-keys",
        "note": "Paid API.",
    },
}

CONFIG_FILE = os.path.expanduser("~/.debate_system_config.json")


# ─────────────────────────────────────────────
#  CONFIG MANAGER
# ─────────────────────────────────────────────

@dataclass
class LLMConfig:
    provider: str = "gemini"
    model: str = "gemini/gemini-1.5-flash"
    api_key: str = ""
    temperature: float = 0.7
    max_tokens: int = 1024
    use_cache: bool = True

    def to_dict(self):
        return {
            "provider": self.provider,
            "model": self.model,
            "api_key": "***" if self.api_key else "",
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "use_cache": self.use_cache,
        }


class LLMConfigManager:
    """
    Manages LLM provider configuration and DSPy LM initialization.
    Supports hot-swapping providers without restart.
    """

    def __init__(self):
        self.current_config: Optional[LLMConfig] = None
        self._load_saved_config()

    def _load_saved_config(self):
        """Load config from disk if available."""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE) as f:
                    data = json.load(f)
                    self.current_config = LLMConfig(**{k: v for k, v in data.items() if k != "api_key"})
            except Exception:
                pass

    def save_config(self, config: LLMConfig, api_key: str = ""):
        """Save config to disk (excluding API key for security)."""
        data = {
            "provider": config.provider,
            "model": config.model,
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "use_cache": config.use_cache,
        }
        with open(CONFIG_FILE, "w") as f:
            json.dump(data, f, indent=2)

    def configure(
        self,
        provider: str,
        model: str,
        api_key: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> tuple[bool, str]:
        """
        Configure and initialize DSPy with the specified provider.
        Returns (success, message).
        """
        if provider not in PROVIDERS:
            return False, f"Unknown provider: {provider}"

        if not api_key.strip():
            return False, f"API key required for {provider}"

        config = LLMConfig(
            provider=provider,
            model=model,
            api_key=api_key.strip(),
            temperature=temperature,
            max_tokens=max_tokens,
        )

        try:
            # Set env var for DSPy's LiteLLM backend
            env_key = PROVIDERS[provider]["api_key_env"]
            os.environ[env_key] = api_key.strip()

            # Also set OPENAI_API_KEY for openrouter (LiteLLM uses it)
            if provider == "openrouter":
                os.environ["OPENROUTER_API_KEY"] = api_key.strip()

            # Initialize DSPy LM
            lm = dspy.LM(
                model=model,
                api_key=api_key.strip(),
                temperature=temperature,
                max_tokens=max_tokens,
                cache=config.use_cache,
            )
            dspy.configure(lm=lm)

            self.current_config = config
            self.save_config(config)

            return True, f"✅ Configured: {PROVIDERS[provider]['label']} → {model}"

        except Exception as e:
            return False, f"❌ Configuration failed: {str(e)}"

    def is_configured(self) -> bool:
        return self.current_config is not None

    def get_status(self) -> str:
        if not self.current_config:
            return "⚠️ Not configured"
        cfg = self.current_config
        return f"✅ {PROVIDERS[cfg.provider]['label']} | {cfg.model}"

    def get_provider_info(self, provider: str) -> dict:
        return PROVIDERS.get(provider, {})

    def list_free_models(self) -> list[str]:
        models = []
        for p, info in PROVIDERS.items():
            models.extend(info["free_models"])
        return models


# Singleton
config_manager = LLMConfigManager()
