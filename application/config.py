
import os
from dotenv import load_dotenv

load_dotenv()


class Config:

    SECRET_KEY = os.getenv("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///cloudmart.db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }


class DevelopmentConfig(Config):

    SECRET_KEY = Config.SECRET_KEY or "development-secret-key"

    DEBUG = True
    TESTING = False



class ProductionConfig(Config):

    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class TestingConfig(Config):

    SECRET_KEY = "cloudmart-test-secret-key"

    TESTING = True
    DEBUG = False
    WTF_CSRF_ENABLED = False

    SQLALCHEMY_DATABASE_URI = "sqlite://"

    SQLALCHEMY_ENGINE_OPTIONS = {}
