from database.model.movie.image import ImageModel
from config import MAX_SIZE_BYTES, ALLOWED_TYPES

from fastapi import HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session




class ProfileImage:
    def __init__(self, db: Session, id: int, image: UploadFile | None = None):
        self.db = db
        self.id = id
        self.image = image
        self.image_bytes: bytes | None = None


    async def prepare_image(self):
        if self.image is None:
            raise HTTPException(status_code=400, detail="Nie przekazano pliku obrazu")

        self._check_type()
        data = await self.image.read()

        if len(data) == 0:
            raise HTTPException(status_code=400, detail="Przesłany plik jest pusty")

        if len(data) > MAX_SIZE_BYTES:
            raise HTTPException(status_code=413, detail="Plik jest za duży")

        self.image_bytes = data
        return data


    def get_profile_image(self):
        statment = select(ImageModel).where(ImageModel.id == self.id, ImageModel.type_data == 'user')
        result = self.db.scalars(statment).first()

        if not result:
            raise HTTPException(status_code=404, detail="Nie istnieje taki obraz dla danego użytkownika")

        return result


    def create_profile_image(self):
        self._empty_image_bytes()
        
        data = ImageModel(id=self.id, type_data= "user", image_data=self.image_bytes)
        self.db.add(data)

        try:
            self.db.commit()
            self.db.refresh(data)
            return data

        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="Obraz profilu dla użytkownika istnieje")



    def edit_profile_image(self):
        self._empty_image_bytes()
        
        edit_data = self.get_profile_image()
        edit_data.image_data = self.image_bytes

        self.db.commit()
        self.db.refresh(edit_data)

        return edit_data


    def delete_profile_image(self):        
        image = self.get_profile_image()

        self.db.delete(image)
        self.db.commit()


    def _check_type(self):
        if self.image.content_type not in ALLOWED_TYPES:
            raise HTTPException(status_code=400, detail="Nieobsługiwany typ pliku")

    def _empty_image_bytes(self):
        if self.image_bytes is None:
            raise HTTPException(status_code=400, detail="Brak wczytanych bajtów obrazu")