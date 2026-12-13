from pydantic import BaseModel


class RefreshTokenRequestSchema(BaseModel):
  refresh_token: str
  token_type: str = "bearer"

class TokenResponseSchema(BaseModel):
  access_token: str
  token_type: str = "bearer"

class TokenDataSchema(BaseModel):
  token: str