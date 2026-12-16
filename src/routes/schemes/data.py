from pydantic import BaseModel
from typing import Optional

class ProcessRequest(BaseModel):
    project_id: str
    file_name: Optional[str] = None
    chunk_size: Optional[int] = 1024  # Default chunk size if not provided
    do_reset: int = 0