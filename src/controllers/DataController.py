from controllers.BaseController import BaseController
from fastapi import UploadFile
from models import ResponseStatus

class DataController(BaseController):
    def __init__(self):
        super().__init__()


    def validate_file(self, file: UploadFile, app_settings):
       from pathlib import Path

       filename = file.filename or ""
       extension = Path(filename).suffix.lower()

       if extension not in app_settings.file_allowed_extensions:
          return False, ResponseStatus.File_Type_Not_Allowed.value
       #if file.content_type not in app_settings.file_allowed_extensions:
           # return False, ResponseStatus.File_Type_Not_Allowed.value

       if file.size > app_settings.file_max_size * 1024 * 1024:
            return False, ResponseStatus.File_Size_Exceeded.value

       return True, ResponseStatus.File_Is_Valid.value

        