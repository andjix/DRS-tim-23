import os


class Config:
    # Sve vrednosti dolaze iz environment promenljivih (.env), nikad iz koda.
    SECRET_KEY = os.environ["SECRET_KEY"]

    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]
    # Pre upotrebe proverava konekciju, da Engine preživi restart baze.
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "connect_args": {"connect_timeout": 3},
    }

    REDIS_URL = os.environ["REDIS_URL"]

    # Dozvoljene adrese klijenta, odvojene zarezom.
    CORS_ORIGINS = os.environ["CORS_ORIGINS"].split(",")
