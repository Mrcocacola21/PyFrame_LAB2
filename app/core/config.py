from pydantic import BaseModel


class Settings(BaseModel):
    # Change this in production or load from environment variables.
    SECRET_KEY: str = "CHANGE_ME_TO_A_RANDOM_SECRET"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Simple admin code used during registration to assign the admin role.
    ADMIN_REGISTRATION_CODE: str = "lab-admin"


settings = Settings()
