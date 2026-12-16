from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse
from logging import getLogger
from models.DataChunkModel import DataChunkModel
from models.ProjectModel import ProjectModel
from routes.schemes.nlp import (
    AnswerResponse,
    PushRequest,
    SearchRequest,
    SearchResponse,
    SearchResult,
)
from controllers import NLPController
from models import ResponseStatus

logger = getLogger("uvicorn.error")

nlp_router = APIRouter(
    prefix="/api/v1/nlp",
    tags=["api_v1","nlp"],
    responses={404: {"description": "Not found"}},
)

@nlp_router.post("/index/push/{project_id}")
async def index_project(project_id: str, request: Request, push_request: PushRequest):
    try:
        project_model = await ProjectModel.create_instance(request.app.db_client)
        project = await project_model.getproject_or_createone(project_id)

        if not project:
            return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, 
                                content={"message": ResponseStatus.Project_not_found.value})


        chunk_model = await DataChunkModel.create_instance(request.app.db_client)

        nlp_controller= NLPController(
            vector_db_client=request.app.vector_db_client,
            generation_client=request.app.generation_client,
            embedding_client=request.app.embedding_client,
            template_parser=request.app.template_parser,

        )

        page_no = 1
        chunks = await chunk_model.get_project_chunks(
            project_id=project.id,
            page_no=page_no,
        )
        if not chunks:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": f"No chunks found for project {project_id}."},
            )

        indexed_items = 0
        do_reset = bool(push_request.do_reset)
        while chunks:
            indexed_items += nlp_controller.index_into_vectordb(
                project=project,
                chunks=chunks,
                do_reset=do_reset,
            )
            do_reset = False
            page_no += 1
            chunks = await chunk_model.get_project_chunks(
                project_id=project.id,
                page_no=page_no,
            )
            #print(indexed_items)

        return JSONResponse(status_code=status.HTTP_200_OK,
                             content={"message": f"Project {project_id} indexed successfully.",
                                      "indexed_items":indexed_items})
    except Exception as e:
        logger.exception("Error indexing project %s", project_id)
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"message": f"Error indexing project {project_id}: {str(e)}"})


@nlp_router.post("/search/{project_id}", response_model=SearchResponse)
def search_project(project_id: str, request: Request, search_request: SearchRequest):
    try:
        nlp_controller = NLPController(
            vector_db_client=request.app.vector_db_client,
            generation_client=request.app.generation_client,
            embedding_client=request.app.embedding_client,
            template_parser=request.app.template_parser,

        )
        matches = nlp_controller.search(
            project_id=project_id,
            query=search_request.query,
            top_k=search_request.top_k,
        )
    except LookupError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"message": str(e)},
        )
    except Exception as e:
        logger.exception("Error searching project %s", project_id)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"message": f"Error searching project {project_id}: {str(e)}"},
        )

    
    results = [
        SearchResult(
            id=str(match.id),
            score=match.score,
            text=(match.payload or {}).get("text"),
            metadata=(match.payload or {}).get("metadata"),
        )
        for match in matches
    ]

    return SearchResponse(
        project_id=project_id,
        query=search_request.query,
        results=results,
    )



@nlp_router.post("/index/answer/{project_id}", response_model=AnswerResponse)
async def answer_rag(request: Request, project_id: str, search_request: SearchRequest):


    project_model = await ProjectModel.create_instance(
        request.app.db_client
    )

    project = await project_model.getproject_or_createone(
        project_id=project_id
    )

    nlp_controller = NLPController(
        vector_db_client=request.app.vector_db_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        template_parser=request.app.template_parser,
    )

    answer, full_prompt, chat_history = nlp_controller.answer_rag_question(
        project_id=project_id,
        query=search_request.query,
        top_k=search_request.top_k,
    )

    if not answer:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseStatus.RAG_ANSWER_FAILED.value
            }
        )

    return AnswerResponse(
        signal=ResponseStatus.RAG_ANSWER_SUCCESS.value,
        answer=answer,
        full_prompt=full_prompt,
        chat_history=chat_history,
        # token_count=token_count,
    )