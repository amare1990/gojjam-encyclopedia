import os
from typing import ClassVar

from dotenv import load_dotenv

load_dotenv()


class Settings:
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development").strip().lower()

    MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")

    DATABASE_NAME = os.getenv("DATABASE_NAME", "gojjam_encyclopedia")

    MONGODB_CONNECT_TIMEOUT_MS = int(
        os.getenv("MONGODB_CONNECT_TIMEOUT_MS", "10000")
    )

    MONGODB_SERVER_SELECTION_TIMEOUT_MS = int(
        os.getenv("MONGODB_SERVER_SELECTION_TIMEOUT_MS", "5000")
    )

    MONGODB_MAX_POOL_SIZE = int(
        os.getenv("MONGODB_MAX_POOL_SIZE", "50")
    )

    MONGODB_MIN_POOL_SIZE = int(
        os.getenv("MONGODB_MIN_POOL_SIZE", "0")
    )

    SECRET_KEY = os.getenv("SECRET_KEY", "development-secret")

    ALGORITHM = os.getenv("ALGORITHM", "HS256")

    ACCESS_TOKEN_EXPIRE_MINUTES = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
    )

    CORS_ORIGINS: ClassVar[list[str]] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ]

    def validate(self):
        if self.ENVIRONMENT not in {"development", "production"}:
            raise ValueError(
                "ENVIRONMENT must be either 'development' or 'production'"
            )

        if self.ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
            raise ValueError(
                "ACCESS_TOKEN_EXPIRE_MINUTES must be greater than zero"
            )

        if self.MONGODB_CONNECT_TIMEOUT_MS <= 0:
            raise ValueError(
                "MONGODB_CONNECT_TIMEOUT_MS must be greater than zero"
            )

        if self.MONGODB_SERVER_SELECTION_TIMEOUT_MS <= 0:
            raise ValueError(
                "MONGODB_SERVER_SELECTION_TIMEOUT_MS must be greater than zero"
            )

        if self.MONGODB_MAX_POOL_SIZE <= 0:
            raise ValueError(
                "MONGODB_MAX_POOL_SIZE must be greater than zero"
            )

        if self.MONGODB_MIN_POOL_SIZE < 0:
            raise ValueError(
                "MONGODB_MIN_POOL_SIZE cannot be negative"
            )

        if self.MONGODB_MIN_POOL_SIZE > self.MONGODB_MAX_POOL_SIZE:
            raise ValueError(
                "MONGODB_MIN_POOL_SIZE cannot exceed MONGODB_MAX_POOL_SIZE"
            )

        if self.ENVIRONMENT == "production":
            if self.SECRET_KEY == "development-secret":
                raise ValueError(
                    "A production SECRET_KEY must be explicitly configured"
                )

            if len(self.SECRET_KEY) < 32:
                raise ValueError(
                    "Production SECRET_KEY must contain at least 32 characters"
                )

            if not self.CORS_ORIGINS:
                raise ValueError(
                    "Production CORS_ORIGINS must contain at least one origin"
                )


settings = Settings()
settings.validate()