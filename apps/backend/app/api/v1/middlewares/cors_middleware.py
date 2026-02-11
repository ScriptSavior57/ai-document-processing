from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


class CORSConfig:
    allow_origins = ["*"]  # Allows all origins
    allow_credentials = True
    allow_methods = ["*"]  # Allows all methods
    allow_headers = ["*"]  # Allows all headers


def setup_cors_middleware(app: FastAPI) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=CORSConfig.allow_origins,
        allow_credentials=CORSConfig.allow_credentials,
        allow_methods=CORSConfig.allow_methods,
        allow_headers=CORSConfig.allow_headers,
    )
