from re import A

from fastapi import Depends, File, UploadFile, status, Request
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from helpers.config import Settings, get_settings
from controllers import DataController, ProcessController, ProjectController
import aiofiles
import logging
from models.ProjectModel import ProjectModel
from models.DataChunkModel import DataChunkModel
from models.db_schemes.datachunk import DataChunk
from models.db_schemes.asset import Asset
from models.AssetModel import AssetModel
from .schemes.data import ProcessRequest
import os

logger = logging.getLogger("uvicorn.error")

data_router = APIRouter(prefix="/api/data", tags=["Data"])

#the concept of tenancy is to ensure that each tenant's data is isolated and secure, 
#preventing unauthorized access or data leakage between tenants. In a multi-tenant architecture, the application must be designed to handle multiple tenants while maintaining data privacy and security.
#file has specific class in fastapi
@data_router.post("/upload/{project_id}")
async def upload_file(request: Request, project_id: str, file: UploadFile = File(...), app_settings: Settings = Depends(get_settings)):
    
    project_model=await ProjectModel.create_instance(request.app.db_client)
    project=await project_model.getproject_or_createone(project_id)

    is_valid, message = DataController().validate_file(file, app_settings)
    
    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": message}
        )

    file_path, file_name = ProjectController().get_file_path(project_id, file.filename)

    

    try:
        async with aiofiles.open(file_path, 'wb') as out_file:
            while chunk := await file.read(app_settings.file_chunk_size):
                await out_file.write(chunk)
    except Exception as e:
        logger.exception(f"Error saving file: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"message": "File upload failed"}
        )
    assetmodel = await AssetModel.create_instance(request.app.db_client)

    asset_resource= Asset(
            asset_project_id=project.id,
            asset_type="file",
            asset_name=file_name,
            asset_size=os.path.getsize(file_path)
    )

    asset_record= await assetmodel.createasset(asset_resource)


    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "message": "File uploaded successfully",
            "file_name": file_name,
            "assetname": str(asset_record.id),
            "project_id": str(project.id)
        }
    )


@data_router.post("/process/{project_id}")
async def process_file(request: Request, processrequest:ProcessRequest):
    project_id= processrequest.project_id
    chunk_size= processrequest.chunk_size
    do_reset= processrequest.do_reset
    
    try:
        process_controller = ProcessController(project_id)
        project_model = await ProjectModel.create_instance(request.app.db_client)
        project = await project_model.getproject_or_createone(project_id)
        if project.id is None:
            raise RuntimeError(f"Project {project_id} has no database id")
        assetmodel = await AssetModel.create_instance(request.app.db_client)
        
        project_files={}
        if processrequest.file_name:
            asset_record=await assetmodel.get_asset_record(
                asset_project_id=project.id,
                                    asset_name=processrequest.file_name,
            )
            project_files = {asset_record.id : asset_record.asset_name}
        else:
            project_assets = await assetmodel.get_all_projectsassets(
                
                    asset_project_id = project.id,
                    asset_type= "file",
                
            )

            project_files={
                record.id : record.asset_name
                for record in project_assets
            }

        if not project_files:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": "No files found for this project"},
            )

        data_chunk_model= await DataChunkModel.create_instance(request.app.db_client)

        no_records=0
        no_of_files=0
        if do_reset == 1:
            await data_chunk_model.delete_chunk_by_projectid(project.id)

        for asset_id, asset_name in project_files.items():
            # file_content=process_controller.get_file_content(file_id=file_name)
            # if file_content is None:
            #     logger.error(f"this file isnot found {file_name}")
            #     continue
            
            chunks = process_controller.process_file(asset_name)
            chunk_objects=[
                DataChunk(
                    chunktext=chunk.page_content,
                    chunkmetadata=chunk.metadata,
                    chunkorder=i+1,
                    chunkprojectid=project.id,
                    chunkassetid=asset_id
                )
                for i,chunk in enumerate(chunks)
            ]
            no_records=await data_chunk_model.insert_many_chunks(chunk_objects)

            no_of_files+=1

        status_code = status.HTTP_200_OK
        return JSONResponse(
            status_code=status_code,
            content={
                "message": "File processed successfully",
                "chunks": [chunk.page_content for chunk in chunks],
                "number of records":no_records,
                "number of files":no_of_files
            }
        )
    except FileNotFoundError as e:
        logger.error(f"Error processing file: {e}")
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"message": str(e)}
        )
    except ValueError as e:
        logger.error(f"Error processing file: {e}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": str(e)}
        )
    except Exception as e:
        logger.exception(f"Error processing file: {e}")
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        return JSONResponse(
            status_code=status_code,
            content={
                "message": "An error occurred while processing the file"
            }
        )