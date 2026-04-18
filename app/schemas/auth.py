from pydantic import BaseModel, Field


class OtpRequestIn(BaseModel):
    phone: str = Field(min_length=8, max_length=20)


class OtpVerifyIn(BaseModel):
    phone: str = Field(min_length=8, max_length=20)
    code: str = Field(min_length=4, max_length=6)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
