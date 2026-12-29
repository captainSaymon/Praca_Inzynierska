from config import url_movie_ids, url_person_ids, api_key, url_movie_details, url_person_details, url_genre_ids, url_image, PAGE_ELEMENTS_AMOUNT

from sqlalchemy.orm import Session
from typing import Optional, Annotated
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, BackgroundTasks, Query, status, Response, Cookie, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from database.connect.connect import Base, engine, get_db
from functions.download.dataID import download_clean_data_id
from functions.download.genreData import download_genre_data_id
from functions.basic import BasicMetods
from functions.download.dataDetails import get_data
from functions.download.image import get_images
from functions.pages.data import movie_pages
from functions.info.person import Person
from functions.info.movie import Movie
from functions.search.data import search_data
from functions.user.movie.action.rating import Rating
from functions.user.user import User
from functions.user.movie.action.review import Review
from functions.security.token import get_id_from_token
from functions.security.key import verification_key
from functions.user.profile_image import ProfileImage
from functions.user.movie.lists.watchlist import Watchlist
from functions.user.movie.lists.favorite import Favorite
from functions.info.rating import count_rates
from functions.user.verification import VerificationAccount
from functions.SMTP.otp import send_smtp_otp

from schema.user.search import SearchSchema
from schema.movie.rating import RatingResponseDetailsSchema, RatingCreateDetailsSchema, RatingAllResponseDetailsSchema
from schema.user.review import ReviewResponseDetailsSchema, ReviewAllResponseDetailsSchema, ReviewCreateDetailsSchema, ReviewEditDetailsSchema
from schema.user.user import UserRegisterDetailsSchema, UsersResponseDetailsSchema, UserLoginDetailsSchema, UsersUpdateDetailsSchema, UserDeleteDetailsSchema, CodeSchema, RegenerateCodeSchema




app = FastAPI()
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Tworzenie tabel przy starcie aplikacji
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="MovieCheck API", lifespan=lifespan)

origins = [
    "http://localhost:4200",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.patch("/update/movie/id", dependencies=[Depends(verification_key)])
@app.get("/create/movie/id", dependencies=[Depends(verification_key)])
async def get_array_movie_id(popularity: int | None = 3, start: bool | None = True,  db: Session = Depends(get_db)):
    url_movie={"movie": url_movie_ids.format(date=BasicMetods.current_date())}
    print(f"[PARAMS] (start: {start}) (popularity: {popularity})")

    await download_clean_data_id(url_movie, db, start, popularity)
    return {"message": "Rozpoczęto pobieranie"}


@app.patch("/update/person/id", dependencies=[Depends(verification_key)])
@app.get("/create/person/id", dependencies=[Depends(verification_key)])
async def get_array_person_id(popularity: int | None = 1, start: bool | None = True, db: Session = Depends(get_db)):
    url_person={"person": url_person_ids.format(date=BasicMetods.current_date())}
    print(f"[PARAMS] (start: {start}) (popularity: {popularity})")

    await download_clean_data_id(url_person, db, start, popularity)
    return {"message": "Rozpoczęto pobieranie"}


@app.patch("/update/genre/id", dependencies=[Depends(verification_key)])
@app.get("/create/genre/id", dependencies=[Depends(verification_key)])
async def get_array_genre_id(db: Session = Depends(get_db)):
    await download_genre_data_id(db, url_genre_ids, key=api_key)

    return {"message": "Rozpoczęto pobieranie"}


@app.get("/create/images", dependencies=[Depends(verification_key)])
async def create_all_images(background_tasks: BackgroundTasks, db: Session = Depends(get_db), table: str = 'both'):
    background_tasks.add_task(get_images, db=db, url_download_image=url_image, table=table)
    return {"message": "Rozpoczęto pobieranie"}


@app.patch("/update/movie/data", dependencies=[Depends(verification_key)])
@app.get("/save/movie/data", dependencies=[Depends(verification_key)])
def save_movie_data_to_database(background_tasks: BackgroundTasks, db: Session = Depends(get_db), start: bool | None = True):
    background_tasks.add_task(get_data, db=db, start=start, api_key=api_key, url=url_movie_details)
    
    return {"message": "Rozpoczęto pobieranie"}


@app.patch("/update/person/data", dependencies=[Depends(verification_key)])
@app.get("/save/person/data", dependencies=[Depends(verification_key)])
def save_person_data_to_database(background_tasks: BackgroundTasks, db: Session = Depends(get_db), start: bool | None = True):
    background_tasks.add_task(get_data, db=db, start=start, api_key=api_key, url=url_person_details)

    return {"message": "Rozpoczęto pobieranie"}






@app.get("/pages/movie")
@app.get("/filters/movie")
def get_movie_data_for_pages(db: Session = Depends(get_db), page: int = 0, number_per_page: int = PAGE_ELEMENTS_AMOUNT, genre: str | None = None, decade: int | None = None, year: int | None = None, new: bool | None = False, production: str | None = None):
    return movie_pages(db, page, number_per_page, genre, decade, year, new, production)


@app.get("/movie/{id}")
def get_choosen_movie_data(id: int, db: Session = Depends(get_db)):
    print(f"[MOVIE]: {id}")
    movie = Movie(db, id)
    return movie.data()


@app.get("/movie/image/{id}")
def get_choosen_movie_image(id: int, db: Session = Depends(get_db)):
    print(f"[MOVIE IMAGE]: {id}")
    movie = Movie(db, id)
    image = movie.image()
    return Response(content=image, media_type="image/jpeg")



@app.get("/person/{id}")
def get_choosen_person_data(id: int, db: Session = Depends(get_db)):
    print(f"[PERSON]: {id}")
    person = Person(db, id)
    return person.data()


@app.get("/person/image/{id}")
def get_choosen_person_image(id: int, db: Session = Depends(get_db)):
    print(f"[PERSON IMAGE]: {id}")
    person = Person(db, id)
    image = person.image()
    return Response(content=image, media_type="image/jpeg")



@app.get("/search", response_model=SearchSchema)
def search(q: Optional[str] = Query(None), db: Session = Depends(get_db)):
    print(f"[SEARCH]: {q}")
    return search_data(db, q)









# REJESTRACJA
@app.post("/user/register", status_code=status.HTTP_200_OK)
@limiter.limit("5/hour")
def register_user(request: Request, data: UserRegisterDetailsSchema, tasks: BackgroundTasks, db: Session = Depends(get_db)):
    return VerificationAccount(db, data, tasks).register()


# POTWIERDZENIE KONTA
@app.post("/user/verification/account", status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
def verify_account(request: Request, data: CodeSchema, response: Response, db: Session = Depends(get_db)):
    return VerificationAccount(db=db, data=data, response=response).verification()


# PONOWNE WYSŁANIE KODU
@app.post("/user/regenerate/code", status_code=status.HTTP_200_OK)
@limiter.limit("5/minute")
def regenerate_code(request: Request, data: RegenerateCodeSchema, tasks: BackgroundTasks, db: Session = Depends(get_db)):
    return VerificationAccount(db, data, tasks).regenerate()


# LOGOWANIE
@app.post("/user/login", status_code=status.HTTP_200_OK)
def login_user(data: UserLoginDetailsSchema, response: Response, db: Session = Depends(get_db)):
    print(f"[LOGIN USER]")
    user = User(db=db, data=data, response=response)
    return user.login()


# WYLOGOWANIE
@app.post("/user/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout_user(response: Response):
    response.delete_cookie(key="refresh_token", path="/user")


# PRZEDLUZENIE TOKENU
@app.post("/user/refresh/token", status_code=status.HTTP_200_OK)
def refresh_user_token(refresh_token: str | None = Cookie(default=None), db: Session = Depends(get_db)):
    print(f"[REFRESH TOKEN]")
    user = User(db=db, refresh_token=refresh_token)
    return user.create_refresh_token()


# DANE UZYTKOWNIKA
@app.get("/user/{id_user}", status_code=status.HTTP_200_OK)
def user_data(id_user: int, db: Session = Depends(get_db)):
    print(f"[LOGIN DATA] user {id_user}")
    user = User(db=db, id=id_user)
    return user.get_user()


# DANE UZYTKOWNIKA Z TOKENEM
@app.get("/user", status_code=status.HTTP_200_OK)
def user_data(id_user: Annotated[int, Depends(get_id_from_token)], db: Session = Depends(get_db)):
    print(f"[LOGIN DATA] user {id_user}")
    user = User(db=db, id=id_user)
    return user.get_user()


# EDYCJA UZYTKOWNIKA
@app.patch("/user/edit", response_model=UsersResponseDetailsSchema, status_code=status.HTTP_202_ACCEPTED)
def edit_user(data: UsersUpdateDetailsSchema, id_user: Annotated[int, Depends(get_id_from_token)], db: Session = Depends(get_db)):
    print(f"[EDIT USER] user {id_user}")
    user = User(db=db, data=data, id=id_user)
    return user.edit()


# USUWANIE UZYTKOWNIKA
@app.delete("/user/delete", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(id_user: Annotated[int, Depends(get_id_from_token)], data: UserDeleteDetailsSchema, db: Session = Depends(get_db)):
    print(f"[DELETE USER] user {id_user}")
    user = User(db=db, id=id_user, data=data)
    user.delete()


# DODAWANIE OBRAZU PROFILU UZYTKOWNIKA
@app.post("/user/create/profile/image", status_code=status.HTTP_201_CREATED)
async def create_profile_image(id: Annotated[int, Depends(get_id_from_token)], image: Annotated[UploadFile, File(...)], db: Session = Depends(get_db)):
    print(f"[CREATE PROFILE IMAGE]")
    profileImage = ProfileImage(db, id, image)
    await profileImage.prepare_image()
    saved = profileImage.create_profile_image()
    return {"status": "obraz zapisany", "type_data": saved.type_data}


# POBIERANIE OBRAZU PROFILU UZYTKOWNIKA PRZEZ ID
@app.get("/user/{id}/profile/image", status_code=status.HTTP_200_OK)
def get_profile_image_by_id(id: int, db: Session = Depends(get_db)):
    print(f"[GET PROFILE IMAGE]")
    profileImage = ProfileImage(db, id)
    image = profileImage.get_profile_image()
    return Response(content=image.image_data, media_type="image/jpeg")


# EDYTOWANIE OBRAZU PROFILU UZYTKOWNIKA
@app.patch("/user/edit/profile/image", status_code=status.HTTP_202_ACCEPTED)
async def edit_profile_image(id: Annotated[int, Depends(get_id_from_token)], image: Annotated[UploadFile, File(...)], db: Session = Depends(get_db)):
    print(f"[EDIT PROFILE IMAGE]")
    profileImage = ProfileImage(db, id, image)
    await profileImage.prepare_image()
    edited = profileImage.edit_profile_image()
    return {"status": "obraz edytowany", "type_data": edited.type_data}


# USUWANIE OBRAZU PROFILU UZYTKOWNIKA
@app.delete("/user/delete/profile/image", status_code=status.HTTP_202_ACCEPTED)
async def delete_profile_image(id: Annotated[int, Depends(get_id_from_token)], db: Session = Depends(get_db)):
    print(f"[delete PROFILE IMAGE]")
    ProfileImage(db, id).delete_profile_image()
    return {"status": "obraz usuniety"}





# USTAWIANIE OCENY
@app.post("/rating/movie", status_code=status.HTTP_201_CREATED)
def create_user_movie_rating(data: RatingCreateDetailsSchema, id_user: Annotated[int, Depends(get_id_from_token)], db: Session = Depends(get_db)):
    print(f"[CREATE RATING]")
    rating = Rating(db=db, data=data, id_user=id_user)
    rating.create()


# POBRANIE ILOSCI OCEN KONKRETNEGO FILMU
@app.get("/rating/movie/{id_movie}/amount", status_code=status.HTTP_200_OK)
def get_movie_rating_amount(id_movie: int, db: Session = Depends(get_db)):
    print(f"[AMOUNT MOVIE RATING] movie {id_movie}")
    return count_rates(db=db, id_movie=id_movie)


# POBRANIE ILOSCI OCEN UZYTKOWNIKA
@app.get("/rating/user/{id_user}/movie/amount", status_code=status.HTTP_200_OK)
def get_user_movie_rating_amount(id_user: int, db: Session = Depends(get_db)):
    print(f"[AMOUNT USER RATING] user {id_user}")
    rating = Rating(db=db, id_user=id_user)
    return rating.count_rates()


# POBIERANIE WSZYSTKICH OCEN UZYTKOWNIKA PROFIL PUBLICZNY
@app.get("/rating/all/movie/user/{id_user}", response_model=RatingAllResponseDetailsSchema, status_code=status.HTTP_200_OK)
def get_all_user_movie_rating_by_id(id_user: int, db: Session = Depends(get_db), page: int = 0, number_per_page: int = PAGE_ELEMENTS_AMOUNT):
    print(f"[SEARCH ALL USER RATING] user {id_user}")
    rating = Rating(db=db, id_user=id_user)
    return rating.search_all(page, number_per_page)


# POBIERANIE OCENY UZYTKOWNIKA
@app.get("/rating/movie/{id_movie}/user", response_model=RatingResponseDetailsSchema, status_code=status.HTTP_200_OK)
def get_user_movie_rating(id_user: Annotated[int, Depends(get_id_from_token)], id_movie: int, db: Session = Depends(get_db)):
    print(f"[SEARCH RATING USER CURRENT MOVIE] movie {id_movie}")
    rating = Rating(db=db, id_user=id_user, id_movie=id_movie)
    return rating.search()






# UTWORZENIE RECENZJI
@app.post("/review/movie", status_code=status.HTTP_201_CREATED)
def create_user_movie_review(data: ReviewCreateDetailsSchema, id_user: Annotated[int, Depends(get_id_from_token)], db: Session = Depends(get_db)):
    print(f"[CREATE REVIEW]")
    review = Review(db=db, data=data, id_user=id_user)
    review.create()


# POBRANIE RECENZJI UZYTKOWNIKA KONKRETNEGO FILMU
@app.get("/review/movie/{id_movie}/user/{id_user}", response_model=ReviewResponseDetailsSchema, status_code=status.HTTP_200_OK)
def get_user_movie_reviews(id_user: int, id_movie: int, db: Session = Depends(get_db)):
    print(f"[SEARCH REVIEW] user {id_user} movie {id_movie}")
    review = Review(db=db, id_user=id_user, id_movie=id_movie)
    return review.search()


# POBIERANIE WSZYSTKICH RECENZJI UZYTKOWNIKA 
@app.get("/review/all/movie/user/{id_user}", response_model=ReviewAllResponseDetailsSchema, status_code=status.HTTP_200_OK)
def get_all_user_movie_reviews(id_user: int, db: Session = Depends(get_db), page: int = 0, number_per_page: int = PAGE_ELEMENTS_AMOUNT):
    print(f"[SEARCH ALL REVIEW] user {id_user}")
    review = Review(db=db, id_user=id_user)
    return {"reviews": review.search_all(page, number_per_page)}


# EDYCJA RECENZJI UZYTKOWNIKA
@app.patch("/review/edit/movie/{id_movie}", response_model=ReviewResponseDetailsSchema, status_code=status.HTTP_201_CREATED)
def edit_user_movie_reviews(data: ReviewEditDetailsSchema, id_user: Annotated[int, Depends(get_id_from_token)], id_movie: int, db: Session = Depends(get_db)):
    print(f"[EDIT REVIEW] movie {id_movie}")
    review = Review(db=db, id_user=id_user, id_movie=id_movie, edit_data=data)
    return review.edit()


# USUWANIE RECENZJI USYTKOWNIKA
@app.delete("/review/delete/movie/{id_movie}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_review(id_user: Annotated[int, Depends(get_id_from_token)], id_movie: int, db: Session = Depends(get_db)):
    print(f"[DELETE REVIEW] movie {id_movie}")
    review = Review(db=db, id_user=id_user, id_movie=id_movie)
    review.delete()







# POBRANIE ELEMENTOW LISTY DO OBEJRZENIA
@app.get("/watchlist", status_code=status.HTTP_200_OK)
def get_list_watchlist(id_user: Annotated[int, Depends(get_id_from_token)], db: Session = Depends(get_db), page: int = 0, number_per_page: int = PAGE_ELEMENTS_AMOUNT):
    print(f"[WATCHLIST]")
    watchlist = Watchlist(db=db, id_user=id_user)
    return watchlist.get_list(page, number_per_page)


# ELEMENT NA LISCIE
@app.get("/watchlist/check/movie/{id_movie}", status_code=status.HTTP_200_OK)
def check_is_on_list_watchlist(id_movie: int, id_user: Annotated[int, Depends(get_id_from_token)], db: Session = Depends(get_db)):
    print(f"[WATCHLIST CHECK] movie {id_movie}")
    watchlist = Watchlist(db=db, id_user=id_user, id_movie=id_movie)
    return bool(watchlist.check())


# DODANIE FILMU DO OBEJRZENIA
@app.post("/watchlist/add/{id_movie}", status_code=status.HTTP_201_CREATED)
def add_movie_to_watchlist(id_user: Annotated[int, Depends(get_id_from_token)], id_movie: int, db: Session = Depends(get_db)):
    print(f"[WATCHLIST ADD MOVIE] movie {id_movie}")
    watchlist = Watchlist(db=db, id_user=id_user, id_movie=id_movie)
    watchlist.add_movie()


# USUWANIE FILMU Z DO OBEJRZENIA
@app.delete("/watchlist/delete/{id_movie}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie_from_watchlist(id_user: Annotated[int, Depends(get_id_from_token)], id_movie: int, db: Session = Depends(get_db)):
    print(f"[WATCHLIST DELETE MOVIE] movie {id_movie}")
    watchlist = Watchlist(db=db, id_user=id_user, id_movie=id_movie)
    watchlist.delete_movie()






# POBRANIE ELEMENTOW LISTY ULUBIONE
@app.get("/favorite", status_code=status.HTTP_200_OK)
def get_list_favorite(id_user: Annotated[int, Depends(get_id_from_token)], db: Session = Depends(get_db), page: int = 0, number_per_page: int = PAGE_ELEMENTS_AMOUNT):
    print(f"[FAVORITE]")
    favorite = Favorite(db=db, id_user=id_user)
    return favorite.get_list(page, number_per_page)


# ELEMENT NA LISCIE
@app.get("/favorite/check/movie/{id_movie}", status_code=status.HTTP_200_OK)
def check_is_on_list_favorite(id_movie: int, id_user: Annotated[int, Depends(get_id_from_token)], db: Session = Depends(get_db)):
    print(f"[FAVORITE CHECK] movie {id_movie}")
    favorite = Favorite(db=db, id_user=id_user, id_movie=id_movie)
    return bool(favorite.check())


# DODANIE FILMU ULUBIONYCH
@app.post("/favorite/add/{id_movie}", status_code=status.HTTP_201_CREATED)
def add_movie_to_favorite(id_user: Annotated[int, Depends(get_id_from_token)], id_movie: int, db: Session = Depends(get_db)):
    print(f"[FAVORITE ADD MOVIE] movie {id_movie}")
    favorite = Favorite(db=db, id_user=id_user, id_movie=id_movie)
    favorite.add_movie()


# USUWANIE FILMU Z ULUBIONYCH
@app.delete("/favorite/delete/{id_movie}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie_from_favorite(id_user: Annotated[int, Depends(get_id_from_token)], id_movie: int, db: Session = Depends(get_db)):
    print(f"[FAVORITE DELETE MOVIE] movie {id_movie}")
    favorite = Favorite(db=db, id_user=id_user, id_movie=id_movie)
    favorite.delete_movie()