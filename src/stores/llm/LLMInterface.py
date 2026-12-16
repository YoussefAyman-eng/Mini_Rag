from abc import ABC, abstractmethod

class LLMInterface(ABC):

    def set_generation_model(model_id:str):
        pass

    def set_embedding_model(self, model_id: str, embedding_size: int | None = None):
        pass

    def generate_text(self, text:str, max_output_tokens:int, chat_history:list=[], temprature:int=None):
        pass

    def embedd_text(self, text:str, documenttype:str):
            pass

    def embedd_texts(self, texts: list[str], documenttype: str):
        pass

    def constructprompt(self, prompt:str, role:str):
            pass

    def count_tokens(self, text: str) -> int | None:
        return None

    def get_context_window_tokens(self) -> int | None:
        return None
        
        