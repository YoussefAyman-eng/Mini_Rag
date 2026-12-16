
import logging
from pyexpat.errors import messages
from typing import Self

from click import prompt
import cohere
from ..LLMInterface import LLMInterface
from ..LLMENUMS import OPENAIENUMS, LLMENUMS, COHEREENUMS


class cohereprovider (LLMInterface):

    def __init__(self, api_key:str,
                 apiurl:str=None, 
                 default_output_max:int=1000, 
                 default_input_max:int=1000,
                   default_generation_temprature:float=0.1):
        self.api_key=api_key
        self.api_url=apiurl

        self.enums=COHEREENUMS

        self.generation_model=None
        
        
        self.embedding_model=None 
        self.embedding_size=None 

        self.default_input_max=default_input_max
        self.default_output_max=default_output_max
        self.default_generation_temprature=default_generation_temprature


        self.Client = cohere.ClientV2(api_key=self.api_key)
        
        self.logger=logging.getLogger(__name__)


    def set_generation_model(self,model_id:str):
            self.generation_model=model_id
    
    def set_embedding_model(self, model_id: str, embedding_size: int | None = None):
        self.embedding_model=model_id 
        self.embedding_size=embedding_size

    # def count_tokens(self, text: str) -> int:
    #     if not self.generation_model:
    #         raise RuntimeError("No generation model has been set for cohere yet")

    #     response = self.Client.tokenize(
    #         text=text,
    #         model=self.generation_model,
    #         offline=True,
    #     )
    #     return len(response.tokens)

    # def get_context_window_tokens(self) -> int | None:
    #     return self.MODEL_CONTEXT_WINDOWS.get(self.generation_model)

    def generate_text(self, text:str, max_output_tokens:int=None, temprature:int=None, chat_history:list=[]):
        if not self.Client:
                    self.logger.error("No client has been set for cohere yet")
                    return None
        
        if not self.generation_model:
                self.logger.error("No generation model has been set for cohere yet")
                return None

        max_output_tokens=max_output_tokens if max_output_tokens else self.default_output_max
        temprature=temprature if temprature else self.default_generation_temprature

        chat_history.append(
             self.constructprompt(prompt=text,role=COHEREENUMS.USER)
        )

        response=self.Client.chat(
             model=self.generation_model,
             messages=chat_history,
             temperature=temprature,
             max_tokens=max_output_tokens,

        )

        if not response or not response.message:
                self.logger.error("Error while generating with cohere")
                return None

        text_content = [
            item.text
            for item in response.message.content or []
            if getattr(item, "type", None) == "text"
            and isinstance(getattr(item, "text", None), str)
        ]
        answer = "\n".join(text_content).strip()
        if not answer:
            content_types = [
                getattr(item, "type", type(item).__name__)
                for item in response.message.content or []
            ]
            self.logger.error(
                "Cohere returned no text content (finish_reason=%s, content_types=%s)",
                getattr(response, "finish_reason", None),
                content_types,
            )
            return None
        return answer

    def embedd_text(self, text:str, documenttype:str):
        embeddings = self.embedd_texts([text], documenttype)
        return embeddings[0] if embeddings else None

    def embedd_texts(
        self,
        texts: list[str],
        documenttype: str,
    ) -> list[list[float]] | None:
        if not texts:
            return []

        if not self.Client:
            self.logger.error("No client has been set for cohere yet")
            return None

        if not self.embedding_model:
            self.logger.error("No Embedding model has been set for cohere yet")
            return None

        inputtype = COHEREENUMS.QUERY
        if documenttype == COHEREENUMS.DOCUMENT:
            inputtype = COHEREENUMS.DOCUMENT
        
        response = self.Client.embed(
            model=self.embedding_model,
            texts=texts,
            input_type=inputtype,
            embedding_types=["float"],
        )

        if (
            not response
            or not response.embeddings
            or not response.embeddings.float
        ):
            self.logger.error("Error while embedding text")
            return None

        embeddings = response.embeddings.float
        if len(embeddings) != len(texts):
            raise RuntimeError(
                f"Cohere returned {len(embeddings)} embeddings for {len(texts)} texts."
            )
        return embeddings

    def constructprompt(self, prompt:str, role:str):
        return {
            "role": role,
            "content": self.process_text(prompt),
        }



    def process_text(self, text:str):
             return text[:self.default_input_max].strip()