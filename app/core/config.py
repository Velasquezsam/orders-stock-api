from typing import Literal

from pydantic import EmailStr, Field, SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = {"hide_input_in_errors": True}
    database_url: SecretStr


class TokenSettings(BaseSettings):
    model_config = {"hide_input_in_errors": True}
    jwt_secret_key: SecretStr = Field(min_length=32)
    jwt_algorithm: Literal["HS256"] = "HS256"
    access_token_expire_minutes: int = Field(default=30, gt=0)


settings = Settings()


class AdminSettings(BaseSettings):
    model_config = {"hide_input_in_errors": True}
    admin_email: EmailStr
    admin_password: SecretStr = Field(min_length=1)
