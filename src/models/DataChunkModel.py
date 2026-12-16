from bson import ObjectId
from pymongo import InsertOne

from .BaseDataModel import BaseDataModel
from .db_schemes.datachunk import DataChunk
from .enums.DataBaseEnum import DataBaseEnum


class DataChunkModel(BaseDataModel):
    def __init__(self, db: object):
        super().__init__(db)
        self.collection = self.db_client[DataBaseEnum.Collection_Chunk_Names.value]

    @classmethod
    async def create_instance(cls,db:object):
        instance= cls(db)
        await instance.__init__collections()
        return instance

    
    async def __init__collections(self):
        collection_names = await self.db_client.list_collection_names()
        if DataBaseEnum.Collection_Project_Name.value not in collection_names:
            self.collection=self.db_client[DataBaseEnum.Collection_Chunk_Names.value]
        indexes=DataChunk.get_indexes()
        for index in indexes:
            await self.collection.create_index(
                keys=index["key"],
                name=index["name"],
                unique=index["unique"]
                )


    async def createchunk(self, chunk: DataChunk) -> DataChunk:
        result = await self.collection.insert_one(chunk.dict(exclude={"id"}))
        chunk.id = result.inserted_id
        return chunk

    async def getchunk(self, chunk_id: str | ObjectId) -> DataChunk | None:
        object_id = ObjectId(chunk_id) if isinstance(chunk_id, str) else chunk_id
        record = await self.collection.find_one({"_id": object_id})
        if record is None:
            return None

        record["id"] = record.pop("_id")
        return DataChunk(**record)

    async def insert_many_chunks(
        self, chunks: list[DataChunk], batch_size: int = 10
    ) -> int:
        if batch_size <= 0:
            raise ValueError("batch_size must be greater than zero")

        inserted_count = 0
        for start in  range(0, len(chunks), batch_size):
            batch = chunks[start : start + batch_size]
            operations = [
                InsertOne(chunk.dict(exclude={"id"}))
                for chunk in batch
            ]
            result = await self.collection.bulk_write(operations)
            inserted_count += result.inserted_count

        return inserted_count


    async def delete_chunk_by_projectid(self,id: ObjectId):
        result= await self.collection.delete_many({
            "chunkprojectid":id
        })
        return result.deleted_count

    async def get_project_chunks(self, project_id: ObjectId, page_no: int=1, pagesize:int=100):
        records= await self.collection.find(
            {
            "chunkprojectid":project_id
            }
        ).sort([("chunkassetid", 1), ("chunkorder", 1), ("_id", 1)]).skip(
            (page_no-1)*pagesize
        ).limit(pagesize).to_list(length=None)

        for record in records:
            record["id"] = record.pop("_id")
        return[
            DataChunk(**rec)
            for rec in records
        ]