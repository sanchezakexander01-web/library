from dotenv import load_dotenv
import os

load_dotenv()

class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "ColorKids")
    DEBUG: bool = os.getenv("DEBUG", "True") == "True"

    DB_SERVER: str = os.getenv("DB_SERVER", "(localdb)\\MSSQLLocalDB")
    DB_NAME: str = os.getenv("DB_NAME", "ColorKidsDB")

    SECRET_KEY: str = os.getenv("SECRET_KEY", "changeme")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "10080")
    )

    @property
    def DATABASE_URL(self) -> str:
        server = self.DB_SERVER.replace("\\", "\\\\")
        return (
            f"mssql+pyodbc://@{self.DB_SERVER}/{self.DB_NAME}"
            f"?driver=ODBC+Driver+17+for+SQL+Server"
            f"&trusted_connection=yes"
        )

settings = Settings()