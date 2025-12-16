import os
import sys

from backend import backend
from data.data_emnist import data_emnist
from data.data_printed import data_printed
from data.data_sudoku import data_sudoku
from logger.logger import LOGGER, logger_setup
from model.model import model
from tests.tests import tests

# Define constants
COMMAND_TABLE = [
    ([], [backend]),
    (["run"], [backend]),
    (["backend"], [backend]),
    (["data"], [data_emnist, data_printed, data_sudoku]),
    (["data-emnist"], [data_emnist]),
    (["data-printed"], [data_printed]),
    (["data-sudoku"], [data_sudoku]),
    (["model"], [model]),
    (["tests"], [tests]),
]

# Error handler for invalid arguments
def arg_error():
    LOGGER.error("Invalid command-line arguments.")

# Run functions based on arguments
def run_function(arguments):
    for command in COMMAND_TABLE:
        if command[0] == arguments:
            for function in command[1]:
                function()
            return

    arg_error()

# Entry point
if __name__ == "__main__":
    logger_setup()
    LOGGER.info("Running backend functions based on command-line arguments.")
    run_function(sys.argv[1:])