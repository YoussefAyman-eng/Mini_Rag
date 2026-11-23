from pydantic import BaseModel, Field
from typing import Optional
from bson.objectid import ObjectId

class Project(BaseModel):
    id: Optional[ObjectId] = Field(default=None)
    name: str
    description: Optional[str] = None

        
