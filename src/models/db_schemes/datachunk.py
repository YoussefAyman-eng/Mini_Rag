from pydantic import BaseModel, Field
from typing import Optional
from bson.objectid import ObjectId

class DataChunk(BaseModel):
    id: Optional[ObjectId] = Field(default=None)
    chunktext:str =Field(...,min_length=1)
    chunkmetadata:dict
    chunkorder:int =Field(..., gt=0)
    chunkprojectid: ObjectId
    chunkassetid:ObjectId


    class Config:
            arbitrary_types_allowed=True

    @classmethod
    def get_indexes(cls):
        return [
        {
            "key":[("chunkprojectid", 1)], 
                "name": "chunk_index_1",
                "unique":False
            }
            ]

class RetreivedDocument(BaseModel):
    score: float
    text: str