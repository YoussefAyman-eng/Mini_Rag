from enum import Enum

class ResponseStatus(Enum):
    File_Type_Not_Allowed = "File type is not allowed."
    File_Size_Exceeded = "File size exceeds the maximum limit."
    File_upload_Success = "File uploaded successfully."
    File_upload_Failure = "File upload failed."
    File_Is_Valid = "File is valid."