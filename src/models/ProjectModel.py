from models.db_schemes.datachunk import DataChunk

from .BaseDataModel import BaseDataModel
from .db_schemes import Project
from .enums.DataBaseEnum import DataBaseEnum
#from pymongo import cursor

class ProjectModel(BaseDataModel):
    def __init__(self, db:object):
        super().__init__(db)
        self.collection=self.db_client[DataBaseEnum.Collection_Project_Name.value]

    @classmethod
    async def create_instance(cls,db:object):
        instance= cls(db)
        await instance.__init__collections()
        return instance

    
    async def __init__collections(self):
        collection_names = await self.db_client.list_collection_names()
        if DataBaseEnum.Collection_Project_Name.value not in collection_names:
            self.collection=self.db_client[DataBaseEnum.Collection_Project_Name.value]
        indexes=Project.get_indexes()
        for index in indexes:
            await self.collection.create_index(
                keys=index["key"],
                name=index["name"],
                unique=index["unique"]
                )

    async def createproject(self, project: Project):
        result = await self.collection.insert_one(project.dict(exclude_none=True))
        project.id = result.inserted_id
        return project

    async def getproject_or_createone(self, project_id:str):
        record = await self.collection.find_one({"project_id":project_id})
        if record is None:
            project = Project(project_id=project_id)
            return await self.createproject(project=project)

        record["id"] = record.pop("_id")
        return Project(**record)

    async def get_all_projects(self, page_size:int=1, page:int=10):

        total_documents= await self.collection.countdocuments({})

        total_pages=total_documents/page_size
        if total_documents % total_pages>0:
            total_pages=total_pages+1

        cursor=self.collection.find().skip((page-1)*page_size).limit(page_size)
        projects=[]
        projects=[
            Project(**Document)
            async for Document in cursor
        ]

        return projects, total_pages