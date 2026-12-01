from langchain.chat_models import init_chat_model
from app.config import get_settings


def create_model():
    settings = get_settings()
    return init_chat_model(settings["model"], model_provider="google_genai", api_key=settings["api_key"])
