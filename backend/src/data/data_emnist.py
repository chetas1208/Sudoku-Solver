from pathlib import Path
from PIL import Image
import csv
import gzip
import numpy as np
import os
import shutil
import struct
import urllib.request
import zipfile

from env import SS_BACKEND_DATA_EMNIST_PATH, SS_BACKEND_DATA_EMNIST_URL
from logger.logger import LOGGER

# Method to extract .gz archives
def extract_gz_files(folder):
    folder = Path(folder)
    content = os.listdir(folder)

    # Loops over each file present in the folder for extracted EMNIST data
    for gz_file in folder.glob("*.gz"):

        # Remove .gz extension
        output_file = folder / gz_file.stem

        LOGGER.info(f"Extracting {gz_file.name} → {output_file.name}.")

        with gzip.open(gz_file, "rb") as f_in:
            with open(output_file, "wb") as f_out:
                shutil.copyfileobj(f_in, f_out)

# Method to load images from extracted EMNIST files
def load_idx_images(path):
    with open(path, "rb") as f:
        _, num_images, rows, cols = struct.unpack(">IIII", f.read(16))
        data = np.frombuffer(f.read(), dtype=np.uint8)
        images = data.reshape(num_images, rows, cols)

        # Rotate and flip images to be upright
        images = np.array([np.fliplr(np.rot90(img, k=3)) for img in images])

        return images

# Method to load labels from extracted EMNIST files
def load_idx_labels(path):
    with open(path, "rb") as f:
        _, num_labels = struct.unpack(">II", f.read(8))
        labels = np.frombuffer(f.read(), dtype=np.uint8)
        return labels

# Big function that turns the matrices into .png files, organizes them, and creates the .csv
def convert_emnist_to_readable(train_images_path, train_labels_path, test_images_path, test_labels_path, output_folder, csv_path):
    output_folder = Path(output_folder)
    output_folder.mkdir(parents=True, exist_ok=True)

    # Data loading
    train_images = load_idx_images(train_images_path)
    train_labels = load_idx_labels(train_labels_path)
    test_images = load_idx_images(test_images_path)
    test_labels = load_idx_labels(test_labels_path)

    # Writing the csv
    with open(csv_path, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["filename", "label"])

        image_number = 0

        # Saving training images
        for img, label in zip(train_images, train_labels):

            # Filtering 0s
            if label == 0:
                continue

            image_number += 1
            filename = f"{image_number:06d}.png"
            filepath = output_folder / filename
            Image.fromarray(img).save(filepath)
            writer.writerow([filename, label])

        # Saving testing images
        for img, label in zip(test_images, test_labels):

            # Filtering 0s
            if label == 0:
                continue

            image_number += 1
            filename = f"{image_number:06d}.png"
            filepath = output_folder / filename
            Image.fromarray(img).save(filepath)
            writer.writerow([filename, label])

# Get emnist data
def data_emnist():
    LOGGER.info(f"Getting emnist data from {SS_BACKEND_DATA_EMNIST_URL}.")
    data_dir = Path(SS_BACKEND_DATA_EMNIST_PATH) / "emnist" # There's two emnist folders
    archive_path = Path(SS_BACKEND_DATA_EMNIST_PATH) / "emnist.zip"
    train_images_path = data_dir / "emnist-digits-train-images-idx3-ubyte"
    train_labels_path = data_dir / "emnist-digits-train-labels-idx1-ubyte"
    test_images_path = data_dir / "emnist-digits-test-images-idx3-ubyte"
    test_labels_path = data_dir / "emnist-digits-test-labels-idx1-ubyte"
    
    # Ensure the data directory exists
    os.makedirs(SS_BACKEND_DATA_EMNIST_PATH, exist_ok=True)

    # Download the data
    LOGGER.info(f"Downloading Data.")
    urllib.request.urlretrieve(SS_BACKEND_DATA_EMNIST_URL, archive_path)
    LOGGER.info(f"Data downloaded.")
    
    # Extract the zip file
    with zipfile.ZipFile(archive_path, "r") as zip_ref:
        zip_ref.extractall(SS_BACKEND_DATA_EMNIST_PATH)

    # Extract the .gz files
    LOGGER.info(f"Extracting Data.")
    extract_gz_files(data_dir)
    LOGGER.info(f"Data Extracted.")
    
    # Convert the data into readable format
    output_folder = Path(SS_BACKEND_DATA_EMNIST_PATH)
    csv_path = Path(SS_BACKEND_DATA_EMNIST_PATH) / "emnist.csv"

    LOGGER.info("Converting EMNIST data into readable format...")
    convert_emnist_to_readable(train_images_path, train_labels_path, test_images_path, test_labels_path, output_folder, csv_path)
    LOGGER.info("Data converted.")

    # Delete downloaded data
    LOGGER.info("Cleaning up temporary files.")
    os.remove(archive_path)
    shutil.rmtree(data_dir)
    LOGGER.info("Temporary files cleaned up.")