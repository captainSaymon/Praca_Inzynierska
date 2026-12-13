import random
import string


class BasicTestMethods:
    
    @staticmethod
    def create_random_characters(length: int = 3):
        char = string.ascii_letters + string.digits
        return "".join(random.choices(char, k=length))
