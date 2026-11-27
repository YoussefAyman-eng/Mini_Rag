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
from .schemes.data import ProcessRequest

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

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "message": "File uploaded successfully",
            "file_name": file_name,
            "project_id": str(project.id)
        }
    )


@data_router.post("/process/{project_id}")
async def process_file(request: Request, processrequest:ProcessRequest):
    project_id= processrequest.project_id
    file_name= processrequest.file_name
    chunk_size= processrequest.chunk_size
    do_reset= processrequest.do_reset
    
    try:
        process_controller = ProcessController(project_id)
        chunks = process_controller.process_file(file_name)
        project_model = await ProjectModel.create_instance(request.app.db_client)
        project = await project_model.getproject_or_createone(project_id)
        if project.id is None:
            raise RuntimeError(f"Project {project_id} has no database id")

        data_chunk_model= await DataChunkModel.create_instance(request.app.db_client)
        chunk_objects=[
            DataChunk(
                chunktext=chunk.page_content,
                chunkmetadata=chunk.metadata,
                chunkorder=i+1,
                chunkprojectid=project.id
            )
            for i,chunk in enumerate(chunks)
        ]
        await data_chunk_model.insert_many_chunks(chunk_objects)

        if do_reset==1:
            _=await data_chunk_model.delete_chunk_by_projectid(project.id)

        status_code = status.HTTP_200_OK
        return JSONResponse(
            status_code=status_code,
            content={
                "message": "File processed successfully",
                "chunks": [chunk.page_content for chunk in chunks]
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