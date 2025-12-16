import logging
import os
import sys

from env import (
    SS_BACKEND_LOGGER_NAME,
    SS_BACKEND_LOGGER_FMT,
    SS_BACKEND_LOGGER_DATEFMT,
    SS_BACKEND_LOGGER_CONSOLELVL,
    SS_BACKEND_LOGGER_FILEPATH,
    SS_BACKEND_LOGGER_FILELVL,
)

# Define constants
LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}
LOGGER = logging.getLogger(SS_BACKEND_LOGGER_NAME)

CONSOLE_LVL = LEVELS[SS_BACKEND_LOGGER_CONSOLELVL.upper()]
FILE_LVL = LEVELS[SS_BACKEND_LOGGER_FILELVL.upper()]

# Setup the logger
def logger_setup():

    # Clear old old handlers
    LOGGER.handlers.clear()

    # Configure the logger
    LOGGER.setLevel(logging.DEBUG)

    # Define the formatter
    formatter = logging.Formatter(
        fmt=SS_BACKEND_LOGGER_FMT,
        datefmt=SS_BACKEND_LOGGER_DATEFMT
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(CONSOLE_LVL)
    console_handler.setFormatter(formatter)

    # File handler
    file_handler = logging.FileHandler(SS_BACKEND_LOGGER_FILEPATH)
    file_handler.setLevel(FILE_LVL)
    file_handler.setFormatter(formatter)

    # Add handlers to the logger
    LOGGER.addHandler(console_handler)
    LOGGER.addHandler(file_handler)

    # Logging everything
    LOGGER.debug(f"Creating a logger named '{SS_BACKEND_LOGGER_NAME}'.")
    LOGGER.debug(f"Using log format: '{SS_BACKEND_LOGGER_FMT}' and date format: '{SS_BACKEND_LOGGER_DATEFMT}'.")
    LOGGER.debug(f"Configuring console output (stdout) at level '{CONSOLE_LVL}'.")
    LOGGER.debug(f"Configuring file output to '{SS_BACKEND_LOGGER_FILEPATH}' at level '{FILE_LVL}'.")
    LOGGER.debug("Logger has been successfully set up.")
