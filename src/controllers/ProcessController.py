from controllers.BaseController import BaseController
from langchain_community.document_loaders import TextLoader, PyMuPDFLoader
import os
from models import ProcessingEnums
from langchain.text_splitter import RecursiveCharacterTextSplitter


class ProcessController(BaseController):
    def __init__(self, project_id: str):
        super().__init__()
        self.project_id = project_id
        self.project_dir = os.path.join(self.storage_dir, self.project_id)

    def get_file_loader(self, file_id: str):
        file_id = file_id.strip()
        if len(file_id) >= 2 and file_id[0] == file_id[-1] == '"':
            file_id = file_id[1:-1].strip()

        file_path = self.get_file_path(file_id)
        file_extension = os.path.splitext(file_id)[1].lower()

        if file_extension not in (ProcessingEnums.TXT.value, ProcessingEnums.PDF.value):
            raise ValueError(f"Unsupported file type: {file_extension}")

        # if not os.path.isfile(file_path):
        #     raise FileNotFoundError(f"File not found: {file_id}")

        if file_extension == ProcessingEnums.TXT.value:
            return TextLoader(file_path)
        return PyMuPDFLoader(file_path)

    def get_file_path(self, file_id: str) -> str:
        """Get the full path of a file within the project directory."""
        return os.path.join(self.project_dir, file_id)

    def get_file_content(self, file_id: str):
        """Load the content of a file within the project directory."""
        loader = self.get_file_loader(file_id)
        return loader.load()

    def process_file(self, file_id: str):
        """Split a file's content into chunks."""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=ProcessingEnums.chunk_size.value,
            chunk_overlap=ProcessingEnums.chunk_overlap.value,
            length_function=len
        )

        file_content = self.get_file_content(file_id)
        file_path = self.get_file_path(file_id)
        file_content_texts = [record.page_content for record in file_content]
        file_content_metadata = [
            {**record.metadata, "file_path": file_path}
            for record in file_content
        ]

        return text_splitter.create_documents(
            file_content_texts,
            metadatas=file_content_metadata
        )