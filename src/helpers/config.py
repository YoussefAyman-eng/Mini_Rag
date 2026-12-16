from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    App_name: str = "Mini-Rag"
    App_version: str = "0.1"
    Open_ai_api_key: str = ""
    file_max_size: int = 10
    file_allowed_extensions: list[str] = [".txt", ".pdf", ".docx"]
    file_chunk_size: int 
    MONGODB_URL: str
    MONGODB_DATABASE: str
    GENERATION_BACKEND: str = None
    EMBEDDING_BACKEND: str = None

    OPENAI_API_KEY: str = None
    OPENAI_API_URL: str = None
    COHERE_API_KEY: str = None

    GENERATION_MODEL: str = None
    EMBEDDING_MODEL: str = None

    INPUT_DEFAULT_MAX_CHARACTERS: int = None
    GENERATION_DEFAULT_MAX_OUTPUT_TOKENS: int = None
    GENERATION_DEFAULT_TEMPRATURE: float = None


    VECTORDB_BACKEND:str
    VECTORDB_PATH:str
    VECTORDB_DEFAULT_DISTANCE_METRIC:str

    PRIMARY_LANG:str
    DEFAULT_LANG:str
    
    class Config:
        env_file = ".env"
       
    def get_settings(self):
        return {
            "app_name": self.App_name,
            "app_version": self.App_version,
            "open_ai_api_key": self.Open_ai_api_key,
            "file_max_size": self.file_max_size,
            "file_allowed_extensions": self.file_allowed_extensions,
            "file_chunk_size": self.file_chunk_size,
            "MONGODB_DATABASE": self.MONGODB_DATABASE,
            "MONGODB_URL": self.MONGODB_URL,
            "GENERATION_BACKEND": self.GENERATION_BACKEND,
            "EMBEDDING_BACKEND": self.EMBEDDING_BACKEND,

            "OPENAI_API_KEY": self.OPENAI_API_KEY,
            "OPENAI_API_URL": self.OPENAI_API_URL,
            "COHERE_API_KEY": self.COHERE_API_KEY,


            "GENERATION_MODEL": self.GENERATION_MODEL,
            "EMBEDDING_MODEL": self.EMBEDDING_MODEL,

            "INPUT_DEFAULT_MAX_CHARACTERS": self.INPUT_DEFAULT_MAX_CHARACTERS,
            "GENERATION_DEFAULT_MAX_OUTPUT_TOKENS": self.GENERATION_DEFAULT_MAX_OUTPUT_TOKENS,
            "GENERATION_DEFAULT_TEMPRATURE": self.GENERATION_DEFAULT_TEMPRATURE,

            "PRIMARY_LANG":self.PRIMARY_LANG,
            "DEFAULT_LANG":self.DEFAULT_LANG
        }

@lru_cache()
def get_settings():
    return Settings()