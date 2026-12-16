from uuid import NAMESPACE_URL, uuid4, uuid5

from stores.llm.LLMInterface import LLMInterface
from stores.llm.templates.locales.template_parser import TemplateParser
from stores.vectordb import vectordbENUMS, vectordbInterface
from stores.vectordb.providers import QDRANTDB

from .BaseController import BaseController
from models.db_schemes import DataChunk, Project
from stores.llm.LLMENUMS import COHEREENUMS, LLMENUMS, OPENAIENUMS

class NLPController(BaseController):
    EMBEDDING_BATCH_SIZE = 32

    def __init__(self, generation_client: LLMInterface, embedding_client: LLMInterface, vector_db_client: vectordbInterface, template_parser:TemplateParser):
        super().__init__()  # Call the constructor of the BaseController
        self.generation_client = generation_client
        self.embedding_client = embedding_client
        self.vector_db_client = vector_db_client
        self.template_parser=template_parser

    def get_collection_name(self, project_id: str):
        return f"collection_{project_id}"

    def get_vectordb_info(self, project_id: str):
        collection_name = self.get_collection_name(project_id)
        return self.vector_db_client.get_collection_info(collection_name=collection_name)

    def reset_vectordb_collection(self, project_id: str, vector_size: int):
        collection_name = self.get_collection_name(project_id)
        self.vector_db_client.create_collection(
            collection_name=collection_name,
            vector_size=vector_size,
            distance=self.app_settings.VECTORDB_DEFAULT_DISTANCE_METRIC,
            do_reset=True,
        )

    @staticmethod
    def _get_collection_vector_size(collection_info) -> int:
        vectors_config = collection_info.config.params.vectors
        vector_size = getattr(vectors_config, "size", None)
        if vector_size is None:
            raise ValueError("Only single-vector Qdrant collections are supported.")
        return vector_size

    def index_into_vectordb(
        self,
        project: Project,
        chunks: list[DataChunk],
        do_reset: bool = False,
    ) -> int:
        if not chunks:
            return 0

        
        collection_name = self.get_collection_name(project.project_id)
        
        texts = [chunk.chunktext for chunk in chunks]
        
        metadatas = [chunk.chunkmetadata for chunk in chunks]
        
        vectors = []
            # batch_size=100
            # batched_vector=[]

            # for index in range(batch_size)
            # vector = self.embedding_client.embedd_text(batched_vector, COHEREENUMS.DOCUMENT)


        for start in range(0, len(texts), self.EMBEDDING_BATCH_SIZE):
            batch_texts = texts[start : start + self.EMBEDDING_BATCH_SIZE]
            
            batch_vectors = self.embedding_client.embedd_texts(
                batch_texts,
                COHEREENUMS.DOCUMENT,
            )
            if batch_vectors is None or len(batch_vectors) != len(batch_texts):
                raise RuntimeError(
                    f"Embedding failed for chunks {start + 1} through "
                    f"{start + len(batch_texts)}."
                )
            for index, vector in enumerate(batch_vectors, start=start):
                if vector is None or len(vector) == 0:
                    raise RuntimeError(f"Embedding failed for chunk {index + 1}.")
                vectors.append(vector)

        vector_size = len(vectors[0])
        if any(len(vector) != vector_size for vector in vectors):
            raise ValueError("Embedding provider returned vectors with inconsistent dimensions.")

        self.embedding_client.embedding_size = vector_size
        collection_exists = self.vector_db_client.is_collection_exists(collection_name)
        if do_reset or not collection_exists:
            self.vector_db_client.create_collection(
                collection_name=collection_name,
                vector_size=vector_size,
                distance=self.app_settings.VECTORDB_DEFAULT_DISTANCE_METRIC,
                do_reset=do_reset,
            )
        else:
            existing_size = self._get_collection_vector_size(
                self.vector_db_client.get_collection_info(collection_name)
            )
            if existing_size != vector_size:
                raise ValueError(
                    f"Collection '{collection_name}' uses {existing_size}-dimensional "
                    f"vectors, but the current embedding model returns {vector_size}. "
                    "Reindex with do_reset=1."
                )

        vector_ids = [
            str(uuid5(NAMESPACE_URL, f"{project.project_id}:{chunk.id}"))
            if chunk.id is not None
            else str(uuid4())
            for chunk in chunks
        ]
        self.vector_db_client.insert_many(
            collection_name=collection_name,
            vectors=vectors,
            texts=texts,
            metadatas=metadatas,
            vector_ids=vector_ids,
        )
        return len(chunks)

    def search(self, project_id: str, query: str, top_k: int = 5):
        collection_name = self.get_collection_name(project_id)
        if not self.vector_db_client.is_collection_exists(collection_name):
            raise LookupError(f"Project {project_id} has not been indexed.")

        query_vector = self.embedding_client.embedd_text(query, COHEREENUMS.QUERY)
        if query_vector is None:
            raise RuntimeError("The embedding provider returned no query embedding.")

        collection_size = self._get_collection_vector_size(
            self.vector_db_client.get_collection_info(collection_name)
        )
        if len(query_vector) != collection_size:
            raise ValueError(
                f"Query embedding has {len(query_vector)} dimensions, but collection "
                f"'{collection_name}' expects {collection_size}. Reindex with do_reset=1."
            )

        return self.vector_db_client.search_by_vector(
            collection_name=collection_name,
            vector=query_vector,
            top_k=top_k,
        )


    def answer_rag_question(self, project_id: Project, query: str, top_k: int = 10):

        answer, full_prompt, chat_history=None, None, None


        # step1: retrieve related documents
        retrieved_documents = self.search(
            project_id=project_id,
            query=query,
            top_k=top_k,
        )

        if not retrieved_documents or len(retrieved_documents)==0:
            return answer, full_prompt, chat_history


        # step2: construct LLM prompt
        system_prompt = self.template_parser.get("rag","system_prompt")
        
        
        document_prompts = "\n".join(
            self.template_parser.get(
                "rag",
                "document_prompt",
                {"doc_num": idx + 1, "chunk_text": doc.text},
            )
            for idx, doc in enumerate(retrieved_documents)
        )

        footer_prompt = self.template_parser.get("rag", "footer_prompt",
                                                 {
                                                     "query":query
                                                 })

        chat_history = [
            self.generation_client.constructprompt(
                prompt=system_prompt,
                role=self.generation_client.enums.SYSTEM,
            )
        ]

        full_prompt = "\n\n".join([footer_prompt, document_prompts])


        answer = self.generation_client.generate_text(
            text=full_prompt,
            chat_history=chat_history
        )

        return answer, full_prompt, chat_history

