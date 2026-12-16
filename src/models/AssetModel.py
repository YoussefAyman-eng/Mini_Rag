#from hamcrest import instance_of

from bson import ObjectId
from pymongo import InsertOne

from .BaseDataModel import BaseDataModel
from .db_schemes.asset import Asset
from .enums.DataBaseEnum import DataBaseEnum


class AssetModel(BaseDataModel):
    def __init__(self, db:object):
        super().__init__(db)
        self.collection=self.db_client[DataBaseEnum.Collection_Asset_Names.value]

    @classmethod
    async def create_instance(cls,db:object):
        instance= cls(db)
        await instance.__init__collections()
        return instance

    
    async def __init__collections(self):
        collection_names = await self.db_client.list_collection_names()
        if DataBaseEnum.Collection_Project_Name.value not in collection_names:
            self.collection=self.db_client[DataBaseEnum.Collection_Asset_Name.value]
        indexes=Asset.get_indexes()
        for index in indexes:
            await self.collection.create_index(
                keys=index["key"],
                name=index["name"],
                unique=index["unique"]
                )    

    async def createasset(self, asset: Asset):
            result = await self.collection.insert_one(asset.dict(exclude_none=True))
            asset.id = result.inserted_id
            return asset
    

    async def get_all_projectsassets(
        self, asset_project_id: str | ObjectId, asset_type: str
    ):
        project_id = (
            ObjectId(asset_project_id)
            if isinstance(asset_project_id, str)
            else asset_project_id
        )
        records = await self.collection.find(
            {"asset_project_id": project_id, "asset_type": asset_type}
        ).to_list(length=None)

        assets = []
        for record in records:
            record["id"] = record.pop("_id")
            assets.append(Asset(**record))

        return assets

    async def get_asset_record(
        self, asset_project_id: str | ObjectId, asset_name: str
    ) -> Asset | None:
        asset_project_id = (
                     ObjectId(asset_project_id)
                     if isinstance(asset_project_id, str)
                     else asset_project_id
                 )
        record = await self.collection.find_one(
            {"asset_project_id": asset_project_id, "asset_name": asset_name}
        )

        if record is None:
            return None

        record["id"] = record.pop("_id")
        return Asset(**record)
    #None means get all 
    
           