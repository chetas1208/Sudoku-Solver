from PIL import Image
import numpy as np
import torch
import cv2

from env import (
    SS_BACKEND_PREDICT_MODEL_PATH,
    SS_BACKEND_PREDICT_BLANK_RATIO,
    SS_BACKEND_PREDICT_BLANK_THRESH,
)
from model.model import create_model, transform
from logger.logger import LOGGER
from preprocessing.preprocessing import (
    get_cells,
    preprocess_cells_blank,
    preprocess_cells_digit,
    preprocess_cells_standard
)

# Define constants
MODEL = None

# Load the prediction model
def load_model():
    global MODEL

    LOGGER.debug("Loading prediction model.")

    MODEL = create_model()
    MODEL.load_state_dict(torch.load(SS_BACKEND_PREDICT_MODEL_PATH, map_location=torch.device('cpu')))
    MODEL.eval()

# Predict digit using the loaded model
def predict_digit(X):
    global MODEL

    # Preprocess input images
    LOGGER.debug("Preprocessing input images.")
    X = [Image.fromarray(x) for x in X]
    X = [transform(x) for x in X]
    X = torch.stack(X)

    # Make predictions
    LOGGER.debug("Making predictions.")
    with torch.no_grad():
        outputs = MODEL(X)
        _, predicted = torch.max(outputs, 1)

    LOGGER.debug(f"Predicted classes: {predicted.tolist()}")
    return predicted

# Correct predictions of 7 to 1 based on vertical line analysis
def correct_7_to_1(x, prediction):

    LOGGER.debug(f"Correcting prediction: {prediction}")

    # Only correct if prediction is 7
    if prediction != 7:
        LOGGER.debug("No correction needed.")
        return prediction

    # Close gaps in the digit using morphological closing
    LOGGER.debug("Applying morphological closing.")
    kernel = np.ones((3,3), np.uint8)
    x = cv2.morphologyEx(x, cv2.MORPH_CLOSE, kernel)

    # Binarize the image
    LOGGER.debug("Binarizing the image.")
    x = (x > 0).astype(np.uint8)
    h, w = x.shape

    # Analyze vertical lines
    LOGGER.debug("Analyzing vertical lines.")
    longest = 0

    for column in range(w):
        current = 0
        for row in range(h):
            if x[row, column] == 1:
                current += 1
                if current > longest:
                    longest = current
            else:
                current = 0

    # Apply correction if longest vertical line is significant
    LOGGER.debug(f"Longest vertical line: {longest}")
    if longest >= (3 * h) / 5:
        LOGGER.debug("Corrected prediction from 7 to 1.")
        return 1

    LOGGER.debug("No correction applied.")

    return prediction

# Predict if the cell is blank
def predict_blank(X):

    LOGGER.debug("Predicting blank cells.")

    blank_predictions = []
    
    for cell in X:    
        # List and sort pixel values
        flat = cell.flatten()
        sorted_pixels = np.sort(flat)

        # Determine trimmed min and max
        lower_idx = int(len(sorted_pixels) * SS_BACKEND_PREDICT_BLANK_RATIO / 100)
        upper_idx = int(len(sorted_pixels) * (100 - SS_BACKEND_PREDICT_BLANK_RATIO) / 100) - 1

        # Calculate difference between trimmed max and min
        min_trimmed = sorted_pixels[lower_idx]
        max_trimmed = sorted_pixels[upper_idx]

        # Calculate difference between trimmed max and min
        LOGGER.debug(f"Trimmed pixel values: min={min_trimmed}, max={max_trimmed}")
        difference = max_trimmed - min_trimmed

        # Determine if cell is blank based on threshold
        is_blank = difference < SS_BACKEND_PREDICT_BLANK_THRESH
        LOGGER.debug(f"Is cell blank: {is_blank}")
        blank_predictions.append(is_blank)
    
    return blank_predictions

# Main prediction function
def predict(image):
    global MODEL

    LOGGER.debug("Starting prediction process.")

    # Load model if not already loaded
    if MODEL is None:
        LOGGER.info("Loading prediction model.")
        load_model()

    # Preprocess image and cut into cells
    LOGGER.info("Preprocessing image and extracting cells.")
    cells = [cell for row in get_cells(image) for cell in row]

    # Predict blank cells
    LOGGER.info("Predicting blank cells.")
    cells_blank = preprocess_cells_blank(cells)
    pred_blank = np.array(predict_blank(cells_blank))

    # Predict digits in non-blank cells
    LOGGER.info("Predicting digits in non-blank cells.")

    pred = np.zeros(len(cells), dtype=int)
    idx = np.nonzero(~pred_blank)[0]

    if len(idx) > 0:
        cells_digit = preprocess_cells_standard([cells[i] for i in idx])
        cells_digit = preprocess_cells_digit(cells_digit)
        pred[idx] = predict_digit(cells_digit) + 1

        # Correct predictions of 7 to 1
        pred[idx] = [correct_7_to_1(cells_digit[i], p) for i, p in enumerate(pred[idx])]

    # Convert predictions to string
    result = "".join(pred.astype(str))
    LOGGER.debug(f"Final prediction result: {result}")

    return result