from helpers.config import Settings, get_settings
from controllers.BaseController import BaseController
import os, re

class ProjectController(BaseController):
    def __init__(self):
        super().__init__()

    def get_file_path(self, project_id: str, file_name: str = None) -> str:
        """
        Get the path for a file within a project directory.
        """
        #adding the file to the storage directory with the project_id as a subdirectory to keep files organized by project
        file_name = self.generate_file_name(file_name, project_id) # Generate a random file name 
        file_path = os.path.join(self.storage_dir, project_id, file_name)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        while os.path.exists(file_path):
            file_name = self.generate_file_name(file_name, project_id)
            file_path = os.path.join(self.storage_dir, project_id, file_name)
        return file_path,file_name

    def generate_file_name(self, original_filename: str, project_id: str) -> str:
        cleaned_filename = re.sub(r'[^a-zA-Z0-9_.-]', '_', original_filename)
        generated_name = f"{project_id}_{self.generate_random_string()}_{cleaned_filename}"
        return generated_name
