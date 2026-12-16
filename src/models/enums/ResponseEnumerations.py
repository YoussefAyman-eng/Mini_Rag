from enum import Enum

class ResponseStatus(Enum):
    File_Type_Not_Allowed = "File type is not allowed."
    File_Size_Exceeded = "File size exceeds the maximum limit."
    File_upload_Success = "File uploaded successfully."
    File_upload_Failure = "File upload failed."
    File_Is_Valid = "File is valid."
    Project_not_found="project is not found"
    Insert_into_VECTORDB_Error="Error while indexing into vector DB"
    Insert_into_VECTORDB_Success="Insertion into VectorDB successed"
    RAG_ANSWER_SUCCESS="Question answered successfully"
    RAG_ANSWER_FAILED="Failed to answer question by rag"