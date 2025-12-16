import cv2
import numpy as np
import pandas as pd
from pathlib import Path

from env import (
    SS_BACKEND_TESTS_LOAD_CSVPATH,
    SS_BACKEND_TESTS_LOAD_FOLDERPATH
)
from logger.logger import LOGGER
from predict.predict import get_cells, predict
from preprocessing.preprocessing import preprocess_cells_blank, preprocess_cells_digit, preprocess_cells_standard

# Load a single image
def load_row(row):
    filename, label = row

    image_path = Path(SS_BACKEND_TESTS_LOAD_FOLDERPATH) / filename
    image = cv2.imread(image_path, cv2.IMREAD_COLOR)

    return image, label

# Load Sudoku data from PNG images and CSV labels
def load_sudoku():

    LOGGER.debug("Loading Sudoku test data.")

    # Read CSV
    df = pd.read_csv(SS_BACKEND_TESTS_LOAD_CSVPATH)
    rows = list(zip(df["filename"], df["label"]))

    X = []
    y = []

    # Load data
    for row in rows:
        image, label = load_row(row)
        X.append(image)
        y.append(label)

    LOGGER.info(f"Loaded Sudoku: X={len(X)}, y={len(y)}")

    return X, y

# Main test function
def tests():
    
    # Load Sudoku data
    LOGGER.info("Loading Sudoku test data.")
    X, y = load_sudoku()

    total_sudokus = len(X)

    correct_global  = 0
    correct_empty   = 0
    total_empty     = 0
    correct_digits  = 0
    total_digits    = 0
    false_zeros     = 0

    correct_sudokus = 0

    for i in range(total_sudokus):

        LOGGER.info(f"Predicting Sudoku {i + 1}/{total_sudokus}.")

        # Get image and truth
        image = X[i]
        truth = y[i]

        # Predict
        prediction = predict(image)

        # Compare prediction with truth
        sudoku_correct = True

        for idx, (p, t) in enumerate(zip(prediction, truth)):
            row, col = divmod(idx, 9)

            # Count totals
            if t == "0":
                total_empty += 1
            else:
                total_digits += 1

            # Check correctness
            if p == t:
                correct_global += 1
                if t == "0":
                    correct_empty += 1
                else:
                    correct_digits += 1
            else:
                sudoku_correct = False
                LOGGER.error(
                    f"Sudoku {i + 1}, cell[{row},{col}] expected={t}, predicted={p}"
                )

                if p == "0":
                    false_zeros += 1

        if sudoku_correct:
            correct_sudokus += 1

        LOGGER.info(
            f"Test {i + 1}/{total_sudokus} - {'Correct' if sudoku_correct else 'Incorrect'}"
        )

    # Compute accuracies
    accuracy_global = correct_global / (total_sudokus * 81)
    accuracy_empty  = correct_empty  / max(total_empty, 1)
    accuracy_digits = correct_digits / max(total_digits, 1)
    accuracy_sudokus = correct_sudokus / total_sudokus
    accuracy_false_zeros = false_zeros / max(total_digits, 1)

    LOGGER.info(" ----------- Results ----------- ")
    LOGGER.info(f"Global accuracy        : {accuracy_global * 100:.2f}%")
    LOGGER.info(f"Accuracy on empty (0)  : {accuracy_empty * 100:.2f}%")
    LOGGER.info(f"Accuracy on digits     : {accuracy_digits * 100:.2f}%")
    LOGGER.info(f"Fully correct Sudokus  : {accuracy_sudokus * 100:.2f}%")
    LOGGER.info(f"False zeros detected   : {accuracy_false_zeros * 100:.2f}%")
