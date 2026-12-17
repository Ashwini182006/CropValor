
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# Common validation settings
class BaseSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


# Signup request
class SignupData(BaseSchema):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


# Login request
class LoginData(BaseSchema):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


# Update profile request
class UpdateProfileData(BaseSchema):
    name: str = Field(min_length=2, max_length=100)


# Safe user details returned to frontend
class UserResponse(BaseSchema):
    id: int
    name: str
    email: EmailStr
    created_at: str
    role: str


# Profile photo response
class ProfilePhotoResponse(BaseSchema):
    success: bool
    photo: str | None = None
    content_type: str | None = None
