import datetime

#from attr import field

from pydantic import BaseModel, Field
from typing import Optional, Required
from bson.objectid import ObjectId
from datetime import datetime


class Asset(BaseModel):
    id:Optional[ObjectId]=Field(default=None)
    asset_project_id: ObjectId
    asset_type:str=Field(...,min_length=1)
    asset_name:str =Field(...,min_length=1)
    asset_size:int =Field(...,gt=0)
    asset_pushed_at: datetime = Field(default_factory=datetime.utcnow)
    asset_config:dict =Field(default=None)

    class Config:
                arbitrary_types_allowed=True
    
    @classmethod
    def get_indexes(cls):
        return [
        {
            "key":[("assetprojectid", 1)], 
                "name": "chunk_index_1",
                "unique":False
            }, 
            {
                        "key": [("asset_project_id", 1), ("asset_name", 1)], 
                            "name": "chunk_name_index_1",
                            "unique":True
                        }


            ]