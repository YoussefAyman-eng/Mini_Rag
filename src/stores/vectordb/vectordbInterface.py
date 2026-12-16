from abc import ABC, abstractmethod

class VectorDBInterface(ABC):
    @abstractmethod
    def connect(self):
        pass

    @abstractmethod
    def disconnect(self):
        pass

    @abstractmethod
    def is_collection_exists(self, collection_name: str) -> bool:
        pass

    @abstractmethod
    def list_collections(self) -> list:
        pass

    @abstractmethod
    def delete_collection(self, collection_name: str):
        pass

    @abstractmethod
    def create_collection(self, collection_name: str, vector_size: int, distance: str, do_reset: bool = False):
        pass

    @abstractmethod
    def get_collection_info(self, collection_name: str) -> dict:
        pass

    @abstractmethod
    def insert_one(self, collection_name: str, vector: list, text: str, metadata: dict = None, vector_id: str = None):
        pass

    @abstractmethod
    def insert_many(self, collection_name: str, vectors: list, texts: list, metadatas: list = None, vector_ids: list = None, batch_size: int = 100):
        pass

    @abstractmethod
    def search_by_vector(self, collection_name: str, vector: list, top_k: int = 5):
        pass