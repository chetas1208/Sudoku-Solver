from PIL import Image
import cv2
import io
import numpy as np
import os

from fastapi import APIRouter, File, HTTPException, UploadFile
from logger.logger import LOGGER
from predict.predict import predict

# Define constants
ROUTER = APIRouter()

# Get name endpoint
@ROUTER.post("/api/predict")
async def endpoint_predict(file: UploadFile = File(...)):
    LOGGER.info("Received request at /api/predict endpoint.")

    # Check if file is provided
    if not file:
        LOGGER.info("No file provided in the request.")
        raise HTTPException(status_code=400, detail="No file provided")

    # Validate file type
    if file.content_type not in ["image/jpeg", "image/jpg", "image/png"]:
        LOGGER.info(f"Unsupported file type: {file.content_type}.")
        raise HTTPException(status_code=400, detail="Only JPG and PNG images are supported")

    # Getting image data from request
    image = await file.read()

    # Open image
    try:
        image = Image.open(io.BytesIO(image))
    except Exception:
        LOGGER.info("Invalid image file provided.")
        raise HTTPException(status_code=400, detail="Invalid image file")

    # Convert image to RGB format if not already
    if image.mode != "RGB":
        LOGGER.info("Converting image to RGB format.")
        image = image.convert("RGB")

    # Convert image to PNG format if not already
    LOGGER.info("Converting image to PNG format.")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    image = buffer.getvalue()

    image = np.frombuffer(image, np.uint8)
    image = cv2.imdecode(image, cv2.IMREAD_COLOR)

    # Predict using the model
    LOGGER.info("Making prediction.")
    prediction = predict(image)

    LOGGER.info(f"Successfully answered request with prediction: {prediction}")
    return {"prediction": prediction}