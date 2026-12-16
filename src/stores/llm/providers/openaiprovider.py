
import logging
from typing import Self

from click import prompt

from ..LLMInterface import LLMInterface
from ..LLMENUMS import OPENAIENUMS, LLMENUMS
from openai import OpenAI

class openaiprovider (LLMInterface):

    def __init__(self, api_key:str,
                 apiurl:str=None, 
                 default_output_max:int=1000, 
                 default_input_max:int=1000,
                   default_generation_temprature:float=0.1):
        
        self.api_key=api_key
        self.api_url=apiurl

        self.enums=OPENAIENUMS

        self.generation_model=None
        
        
        self.embedding_model=None 
        self.embedding_size=None 

        self.default_input_max=default_input_max
        self.default_output_max=default_output_max
        self.default_generation_temprature=default_generation_temprature


        self.client=OpenAI(api_key=api_key
                )

        self.logger=logging.getLogger(__name__)

    def set_generation_model(self,model_id:str):
        self.generation_model=model_id

    def set_embedding_model(self, model_id: str, embedding_size: int | None = None):
        self.embedding_model=model_id 
        self.embedding_size=embedding_size

    def generate_text(self, text:str, max_output_tokens:int=None, temprature:int=None, chat_history:list=[]):
        if not self.client:
                    self.logger.error("No client has been set for open ai yet")
                    return None
        
        if not self.generation_model:
                self.logger.error("No generation model has been set for open ai yet")
                return None

        max_output_tokens=max_output_tokens if max_output_tokens else self.default_output_max
        temprature=temprature if temprature else self.default_generation_temprature

        chat_history.append(
             self.constructprompt(prompt=text,role=OPENAIENUMS.USER)
        )
        response = self.client.chat.completions.create(
             model=self.generation_model,
             max_tokens=max_output_tokens,
             temperature=temprature,
             messages=chat_history,
        )

        if not response or not response.choices:
            self.logger.error("Error while generating with openai")
            return None

        answer = response.choices[0].message.content
        if not answer:
            self.logger.error("OpenAI returned an empty response")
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

        if not self.client:
            self.logger.error("No client has been set for open ai yet")
            return None

        if not self.embedding_model:
            self.logger.error("No Embedding model has been set for open ai yet")
            return None

        response = self.client.embeddings.create(
            model=self.embedding_model,
            input=texts,
        )
        if not response or not response.data:
            self.logger.error("Error while embedding text")
            return None

        data = sorted(response.data, key=lambda item: item.index)
        if len(data) != len(texts) or any(not item.embedding for item in data):
            raise RuntimeError(
                f"OpenAI returned {len(data)} embeddings for {len(texts)} texts."
            )
        return [item.embedding for item in data]



    def constructprompt(self, prompt:str, role:str):
        return {
            "role": role,
            "content": self.process_text(prompt),
        }

    def process_text(self, text:str):
         return text[:self.default_input_max].strip()