from pydantic import BaseModel, ConfigDict


class ImagePathSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    path: str

class ImageSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type_data: str
    image_data: bytes