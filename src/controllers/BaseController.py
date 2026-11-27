from helpers.config import get_settings
#all controllers can see settings easily by inheriting from BaseController
import os
import random
import string

class BaseController:
    def __init__(self):
        self.app_settings = get_settings()

    base_dir=os.path.dirname(os.path.dirname(__file__))
    storage_dir=os.path.join(base_dir, "assets", "files")

    def generate_random_string(self, length=8):
        """Generate a random string of fixed length."""
        letters = string.ascii_letters + string.digits
        return ''.join(random.choice(letters) for i in range(length))
