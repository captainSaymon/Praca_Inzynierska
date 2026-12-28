import os
from dotenv import load_dotenv
from fastapi.security import OAuth2PasswordBearer


load_dotenv()

# KLUCZE I DANE ENV
api_key = os.getenv('KEY')
secret_key = os.getenv('SECRET_KEY')
algorithm = os.getenv('ALGORITHM')
access_token_minutes = os.getenv('ACCESS_TOKEN_MINUTES')
refresh_token_days = os.getenv('REFRESH_TOKEN_DAYS')

# ADRESY URL TMDB API
url_movie_details = 'https://api.themoviedb.org/3/movie/{ID}'
url_person_details = 'https://api.themoviedb.org/3/person/{ID}'
url_movie_ids = 'http://files.tmdb.org/p/exports/movie_ids_{date}.json.gz'
url_person_ids = 'https://files.tmdb.org/p/exports/person_ids_{date}.json.gz'
url_genre_ids = 'https://api.themoviedb.org/3/genre/movie/list'
url_image = 'https://image.tmdb.org/t/p/w500'

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# KONFIGURACJA PLIKU OBRAZU UZYTKOWNIKA
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_SIZE_BYTES = 5 * 1024 * 1024

# KLUCZ
AUTOMATION_KEY = os.getenv("AUTOMATION_KEY", "")

# ILOSC ELEMENTOW NA STRONE
PAGE_ELEMENTS_AMOUNT = 10

# WYSYLANIE EMIAL
SMTP_KEY = os.getenv("SMTP_KEY", "")
OTP_TIME = int(os.getenv("OTP_TIME"))

# WERYFIKACJA 
CODE_KEY = os.getenv("CODE_KEY", "")
COOLDOWN = int(os.getenv("COOLDOWN"))
ATTEMPTS_MAX = int(os.getenv("ATTEMPTS_MAX"))
SENDS_MAX = int(os.getenv("SENDS_MAX"))