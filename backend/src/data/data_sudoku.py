from pathlib import Path
from PIL import Image
import csv
import os
import urllib.request
import zipfile

from env import SS_BACKEND_DATA_SUDOKU_PATH, SS_BACKEND_DATA_SUDOKU_URL
from logger.logger import LOGGER

# Get sudoku data
def data_sudoku():
    LOGGER.info(f"Getting sudoku data from {SS_BACKEND_DATA_SUDOKU_URL}.")

    archive_path = Path(SS_BACKEND_DATA_SUDOKU_PATH) / "sudoku.zip"
    csv_path = Path(SS_BACKEND_DATA_SUDOKU_PATH) / "sudoku.csv"
    data_dir = Path(SS_BACKEND_DATA_SUDOKU_PATH) / "sudoku"

    # Ensure the data directory exists
    os.makedirs(SS_BACKEND_DATA_SUDOKU_PATH, exist_ok=True)

    # Download data
    LOGGER.info(f"Downloading sudoku data to {archive_path}.")
    urllib.request.urlretrieve(SS_BACKEND_DATA_SUDOKU_URL, archive_path)

    # Unzip data
    LOGGER.info(f"Extracting sudoku data.")
    with zipfile.ZipFile(archive_path, 'r') as zip_ref:
        zip_ref.extractall(SS_BACKEND_DATA_SUDOKU_PATH)

    # Remove the archive
    os.remove(archive_path)

    # Open new CSV file
    LOGGER.info(f"Converting sudoku images to png and creating csv at {csv_path}.")
    with open(csv_path, "w") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["filename", "label"])

        image_number = 0

        for jpg_file in data_dir.glob("*.jpg"): # Two sukoku folders
            image_number += 1

            png_file = Path(SS_BACKEND_DATA_SUDOKU_PATH) / f"{image_number:03d}.png"
            dat_file = data_dir / f"{jpg_file.stem}.dat"

            # Convert jpg to png
            img = Image.open(jpg_file)
            img.save(png_file)

            # Read label from dat file
            with open(dat_file, "r") as dat:
                label = "".join(dat.readlines()[2:]).replace(" ", "").replace("\n", "").strip()

            # Write to csv
            writer.writerow([png_file.name, label])

            # Remove original jpg and dat files
            os.remove(jpg_file)
            os.remove(dat_file)

    # Remove the data directory
    os.rmdir(data_dir)