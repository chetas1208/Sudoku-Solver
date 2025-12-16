from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
import uvicorn

from env import SS_BACKEND_FRONTEND_URLS, SS_BACKEND_HOST, SS_BACKEND_PORT
from logger.logger import LOGGER
from endpoints.endpoints import ROUTER

# Define constants
APP = FastAPI()
APP.add_middleware(
    CORSMiddleware,
    allow_origins=SS_BACKEND_FRONTEND_URLS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

APP.include_router(ROUTER)

# Launch backend application
def backend():
    LOGGER.info(
        f"Starting backend on {SS_BACKEND_HOST}:{SS_BACKEND_PORT} "
        f"with allowed origins: {SS_BACKEND_FRONTEND_URLS}."
    )
    uvicorn.run(APP, host=SS_BACKEND_HOST, port=SS_BACKEND_PORT)