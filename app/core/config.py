from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    
    APP_NAME: str = "CoughX Backend"
    
    # database
    MONGO_HOST: str
    MONGO_PORT: int = 27017
    MONGO_USERNAME: str
    MONGO_PASSWORD: str
    MONGO_DB_NAME: str
    MONGO_AUTH_SOURCE: str = "admin"

    @computed_field
    def MONGO_URI(self) -> str:
        uri = f"mongodb://{self.MONGO_USERNAME}:{self.MONGO_PASSWORD}@{self.MONGO_HOST}:{self.MONGO_PORT}/{self.MONGO_DB_NAME}"

        if self.MONGO_AUTH_SOURCE == "admin":
            uri += "?authSource=admin"
        return uri

settings = Settings()
