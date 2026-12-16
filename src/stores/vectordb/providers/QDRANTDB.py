import logging
from uuid import uuid4

from qdrant_client import QdrantClient, models

from ..vectordbInterface import VectorDBInterface
from models.db_schemes import RetreivedDocument

logger = logging.getLogger(__name__)


class QdrantDB(VectorDBInterface):
    def __init__(
        self,
        host: str = "localhost",
        db_path: str = None,
        distance_metric: str = "COSINE",
        port: int = 6333,
    ):
        self.db_path = db_path
        self.host = host
        self.port = port
        self.distance_metric = self._get_distance_metric(distance_metric)
        self.client = self._create_client()

    @staticmethod
    def _get_distance_metric(distance: str) -> models.Distance:
        distance_metrics = {
            "COSINE": models.Distance.COSINE,
            "EUCLIDEAN": models.Distance.EUCLID,
            "DOT": models.Distance.DOT,
        }
        try:
            return distance_metrics[distance]
        except KeyError as exc:
            raise ValueError(f"Invalid distance metric: {distance}") from exc

    def _create_client(self) -> QdrantClient:
        if self.db_path:
            return QdrantClient(path=self.db_path)
        return QdrantClient(host=self.host, port=self.port)

    def connect(self):
        if self.client is None:
            self.client = self._create_client()

    def disconnect(self):
        if self.client is not None:
            self.client.close()
            self.client = None

    def is_collection_exists(self, collection_name: str) -> bool:
        return self.client.collection_exists(collection_name=collection_name)

    def get_collection_info(self, collection_name: str):
        return self.client.get_collection(collection_name=collection_name)

    def list_collections(self) -> list:
        return self.client.get_collections().collections

    def delete_collection(self, collection_name: str):
        if self.is_collection_exists(collection_name):
            self.client.delete_collection(collection_name=collection_name)

    def create_collection(
        self,
        collection_name: str,
        vector_size: int,
        distance: str,
        do_reset: bool = False,
    ):
        if do_reset:
            self.delete_collection(collection_name)

        distance_metric = self._get_distance_metric(distance)
        self.client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=vector_size,
                distance=distance_metric,
            ),
            hnsw_config=models.HnswConfigDiff(ef_construct=200, m=16),
            optimizers_config=models.OptimizersConfigDiff(indexing_threshold=1000),
        )
        return True

    def insert_one(
        self,
        collection_name: str,
        vector: list,
        text: str,
        metadata: dict = None,
        vector_id: str = None,
    ):
        if not self.is_collection_exists(collection_name):
            raise ValueError(f"Cannot insert into '{collection_name}', it does not exist.")

        payload = {"text": text}
        if metadata is not None:
            payload["metadata"] = metadata

        try:
            self.client.upsert(
                collection_name=collection_name,
                points=[
                    models.PointStruct(
                        id=vector_id if vector_id is not None else str(uuid4()),
                        vector=vector,
                        payload=payload,
                    )
                ],
            )
        except Exception:
            logger.exception(
                "Error inserting record into collection '%s'",
                collection_name,
            )
            raise

    def insert_many(
        self,
        collection_name: str,
        vectors: list,
        texts: list,
        metadatas: list = None,
        vector_ids: list = None,
        batch_size: int = 100,
    ):
        if batch_size <= 0:
            raise ValueError("batch_size must be greater than zero")

        if metadatas is None:
            metadatas = [None] * len(vectors)
        if vector_ids is None:
            vector_ids = [None] * len(vectors)

        if not (len(vectors) == len(texts) == len(metadatas) == len(vector_ids)):
            raise ValueError(
                "vectors, texts, metadatas, and vector_ids must have matching lengths"
            )

        if not self.is_collection_exists(collection_name):
            raise ValueError(f"Cannot insert into '{collection_name}', it does not exist.")

        for start in range(0, len(vectors), batch_size):
            end = start + batch_size
            points = [
                models.PointStruct(
                    id=vector_id if vector_id is not None else str(uuid4()),
                    vector=vector,
                    payload=(
                        {"text": text, "metadata": metadata}
                        if metadata is not None
                        else {"text": text}
                    ),
                )
                for vector, text, metadata, vector_id in zip(
                    vectors[start:end],
                    texts[start:end],
                    metadatas[start:end],
                    vector_ids[start:end],
                )
            ]

            try:
                self.client.upsert(collection_name=collection_name, points=points)
            except Exception:
                logger.exception(
                    "Error inserting records into collection '%s'",
                    collection_name,
                )
                raise

    def search_by_vector(self, collection_name: str, vector: list, top_k: int = 5):
        try:
            results= self.client.search(
                collection_name=collection_name,
                query_vector=vector,
                limit=top_k,
            )

            if not results:
                return None
            
            return [
                RetreivedDocument(score=result.score, text=result.payload["text"])
                for result in results
            ]

        except Exception:
            logger.exception(
                "Error searching in collection '%s'",
                collection_name,
            )
            raise
