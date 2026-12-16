from .providers import QdrantDB
from .vectordbENUMS import VECTORDBENUMS
from controllers.BaseController import BaseController
from helpers.config import Settings


class VectorDBProviderFactory:

    def __init__(self, config: Settings):
        self.config = config
        self.base_controller = BaseController()  # Initialize BaseController to access its methods

    def create(self, provider_name:str):
        if provider_name == VECTORDBENUMS.QDRANT:
            db_path = self.base_controller.get_database_path(self.config.VECTORDB_PATH)
            return QdrantDB(db_path=db_path, distance_metric=self.config.VECTORDB_DEFAULT_DISTANCE_METRIC)
        