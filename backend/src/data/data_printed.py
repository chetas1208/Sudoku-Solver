from pathlib import Path
from PIL import Image
import csv
import cv2
import numpy as np
import os
import shutil
import urllib.request
import zipfile

from env import SS_BACKEND_DATA_PRINTED_PATH, SS_BACKEND_DATA_PRINTED_URL
from logger.logger import LOGGER
from preprocessing.preprocessing import preprocess_cell_standard, preprocess_cell_digit

# Get printed data
def data_printed():
    LOGGER.info(f"Getting printed data from {SS_BACKEND_DATA_PRINTED_URL}.")

    archive_path = Path(SS_BACKEND_DATA_PRINTED_PATH) / "printed.zip"
    csv_path = Path(SS_BACKEND_DATA_PRINTED_PATH) / "printed.csv"
    data_dir = Path(SS_BACKEND_DATA_PRINTED_PATH) / "training_data"

    # Ensure the data directory exists
    os.makedirs(SS_BACKEND_DATA_PRINTED_PATH, exist_ok=True)

    # Download data
    LOGGER.info(f"Downloading printed data to {archive_path}.")
    urllib.request.urlretrieve(SS_BACKEND_DATA_PRINTED_URL, archive_path)

    # Unzip data
    LOGGER.info(f"Extracting printed data.")
    with zipfile.ZipFile(archive_path, 'r') as zip_ref:
        zip_ref.extractall(SS_BACKEND_DATA_PRINTED_PATH)

    # Remove the archive
    os.remove(archive_path)

    # Open new CSV file
    LOGGER.info(f"Moving printed images and creating csv at {csv_path}.")
    with open(csv_path, "w") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["filename", "label"])

        image_number = 0

        for i in range(1, 10):
            for source in data_dir.glob(f"{i}/*.png"):
                image_number += 1

                # Move to new folder
                dest = Path(SS_BACKEND_DATA_PRINTED_PATH) / f"{image_number:03d}.png"

                image = Image.open(source)
                image = np.array(image)

                # Preprocess the image
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
                image = preprocess_cell_standard(image)
                image = preprocess_cell_digit(image)

                # Save the image
                cv2.imwrite(dest, image)

                # Write to csv
                writer.writerow([dest.name, str(i)])

    # Remove the data directory
    shutil.rmtree(data_dir)