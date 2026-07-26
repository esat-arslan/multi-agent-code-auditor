from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings

def get_llm(temperature:float = settings.GEMINI_TEMPERATURE) -> ChatGoogleGenerativeAI:
    """Factory function to instantiate Gemini model via LangChain"""
    return ChatGoogleGenerativeAI(
        model = settings.GEMINI_MODEL,
        google_api_key = settings.GOOGLE_API_KEY,
        temperature = temperature,
        max_retries=6,
    )