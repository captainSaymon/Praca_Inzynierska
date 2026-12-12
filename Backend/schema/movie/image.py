from pydantic import BaseModel, ConfigDict


class ImagePathSchema(BaseModel):
    id: int
    path: str

    model_config = ConfigDict(populate_by_name=True)

class ImageSchema(BaseModel):
    id: int
    type_data: str
    image_data: bytes

    model_config = ConfigDict(populate_by_name=True)