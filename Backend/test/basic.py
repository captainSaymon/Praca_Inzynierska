import random
import string

from pathlib import Path

PATH = Path(__file__).resolve().parent / "integration" / "user" / "assets"



class BasicTestMethods:

    @staticmethod
    def create_random_characters(length: int = 3):
        char = string.ascii_letters + string.digits
        return "".join(random.choices(char, k=length))


    @staticmethod
    def get_image(is_edit: bool = True, name: str | None = None):
        if is_edit and not name:
            name = "test_profile.jpg"
        elif not is_edit and not name:
            name = "test_edit_profile.jpg"
            
        content = "image/jpeg"
        filepath = PATH/name

        if not filepath.exists():
            raise FileNotFoundError(f"Brak obrazka {filepath}")

        return (name, filepath.read_bytes(), content)