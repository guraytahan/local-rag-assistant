"""Ortak konfigürasyon ve Foundry Local SDK başlatma."""

from foundry_local_sdk import Configuration, FoundryLocalManager

APP_NAME = "local_rag_assistant"
DB_PATH = "knowledge.db"
DOCS_DIR = "docs"

# Foundry Local katalogundaki model alias'ları
EMBEDDING_MODEL = "qwen3-embedding-0.6b"
CHAT_MODEL = "phi-3.5-mini"

TOP_K = 3  # Kaç chunk retrieve edilecek

_manager = None


def get_manager() -> FoundryLocalManager:
    """SDK'yı bir kez başlatıp manager singleton'ını döndürür."""
    global _manager
    if _manager is None:
        FoundryLocalManager.initialize(Configuration(app_name=APP_NAME))
        _manager = FoundryLocalManager.instance
    return _manager


def load_model(alias: str):
    """Modeli katalogdan alır, gerekiyorsa indirir ve yükler."""
    manager = get_manager()
    model = manager.catalog.get_model(alias)
    model.download(
        lambda p: print(f"\r{alias} indiriliyor: {p:.1f}%", end="", flush=True)
    )
    print()
    model.load()
    print(f"{alias} yüklendi.")
    return model
