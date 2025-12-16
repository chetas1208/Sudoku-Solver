from pathlib import Path
from PIL import Image
import os
import pandas as pd
import torch
import torch.multiprocessing as mp
import torchvision.transforms.v2 as transforms

from env import (
    SS_BACKEND_MODEL_LOAD_BATCH,
    SS_BACKEND_MODEL_LOAD_FOLDERPATH,
    SS_BACKEND_MODEL_LOAD_CSVPATH,
    SS_BACKEND_MODEL_LOAD_WORKERS,
    SS_BACKEND_MODEL_SAVE_PATH,
    SS_BACKEND_MODEL_SPLIT_SEED,
    SS_BACKEND_MODEL_SPLIT_TRAIN,
    SS_BACKEND_MODEL_SPLIT_VALIDATION,
    SS_BACKEND_MODEL_TRAINING_BATCH,
    SS_BACKEND_MODEL_TRAINING_CLASSES,
    SS_BACKEND_MODEL_TRAINING_EPOCHS,
    SS_BACKEND_MODEL_TRAINING_GPU,
    SS_BACKEND_MODEL_TRAINING_LR,
    SS_BACKEND_MODEL_TRAINING_LR_FACTOR,
    SS_BACKEND_MODEL_TRAINING_LR_PATIENCE,
)
from logger.logger import LOGGER

# Define constants
transform = transforms.Compose([
    transforms.Resize((28, 28)), # Resize to 28x28
    transforms.ToImage(), # Convert to tensor
    transforms.ToDtype(torch.float32, scale=True), # Scale to [0, 1]
    transforms.Normalize((0.5,), (0.5,)), # [-1, 1]
])

# Augmentation transform for training
augment_transform = transforms.Compose([
    transforms.RandomRotation(5),
    transforms.RandomAffine(degrees=0, translate=(0.05, 0.05)),
])

# Load and Transform a single image
def load_row(row):
    filename, label = row

    image_path = Path(SS_BACKEND_MODEL_LOAD_FOLDERPATH) / filename
    with Image.open(image_path) as image:
        image = image.convert("L")
        image = transform(image)

    label = int(label)

    return image, label

# Load a batch of images and labels
def load_batch(batch):
    images = []
    labels = []

    for row in batch:

        image, label = load_row(row)

        images.append(image)
        labels.append(label)

    LOGGER.debug(f"Loaded batch of {len(batch)} images")
    X = torch.stack(images)
    y = torch.tensor(labels, dtype=torch.long)

    return X, y

# Load training data from PNG images and CSV labels
def load_training_data():
    LOGGER.info("Loading training data.")

    # Read CSV
    df = pd.read_csv(SS_BACKEND_MODEL_LOAD_CSVPATH)
    rows = list(zip(df["filename"], df["label"]))

    # Load data in parallel
    batches = [
        rows[i:i + SS_BACKEND_MODEL_LOAD_BATCH]
        for i in range(0, len(rows), SS_BACKEND_MODEL_LOAD_BATCH)
    ]

    X_batches = []
    y_batches = []

    # Multiprocessing pool
    with mp.Pool(processes=SS_BACKEND_MODEL_LOAD_WORKERS) as pool:
        for batch_num, result in enumerate(pool.imap(load_batch, batches)):
            images, labels = result
            X_batches.append(images)
            y_batches.append(labels)

            LOGGER.debug(f"Loaded {batch_num + 1}/{len(batches)} batches.")

    # Concatenate all batches
    X = torch.cat(X_batches, dim=0)
    y = torch.cat(y_batches, dim=0)

    # Adjust labels to be 0-indexed
    y = y - 1 

    LOGGER.info(f"Loaded training data: X={tuple(X.shape)}, y={tuple(y.shape)}")

    return X, y

# Split data into train and test sets
def split_data(X, y):
    LOGGER.info(
        "Splitting data: train ratio=%s, valid ratio=%s",
        SS_BACKEND_MODEL_SPLIT_TRAIN,
        SS_BACKEND_MODEL_SPLIT_VALIDATION,
    )
    # Shuffle data
    torch.manual_seed(SS_BACKEND_MODEL_SPLIT_SEED)
    permutation = torch.randperm(len(X))
    X = X[permutation]
    y = y[permutation]

    # Split data
    total_samples = len(X)
    train_size = int(total_samples * SS_BACKEND_MODEL_SPLIT_TRAIN)
    val_size = int(total_samples * SS_BACKEND_MODEL_SPLIT_VALIDATION)

    X_train = X[:train_size]
    y_train = y[:train_size]
    X_val = X[train_size:train_size + val_size]
    y_val = y[train_size:train_size + val_size]
    X_test = X[train_size + val_size:]
    y_test = y[train_size + val_size:]

    LOGGER.info(
        f"Split data: train={len(X_train)}, "
        f"val={len(X_val)}, test={len(X_test)}"
    )

    return X_train, y_train, X_val, y_val, X_test, y_test

# Create a simple neural network model
def create_model():
    LOGGER.info("Creating model.")

    # CNN implementation with BatchNorm and Dropout
    model = torch.nn.Sequential(
        # Block 1
        torch.nn.Conv2d(1, 32, kernel_size=3, padding=1),
        torch.nn.BatchNorm2d(32),
        torch.nn.ReLU(),
        torch.nn.MaxPool2d(2, 2),
        
        # Block 2
        torch.nn.Conv2d(32, 64, 3, padding=1),
        torch.nn.BatchNorm2d(64),
        torch.nn.ReLU(),
        torch.nn.MaxPool2d(2, 2),

        # Block 3
        torch.nn.Conv2d(64, 128, kernel_size=3, padding=1),
        torch.nn.BatchNorm2d(128),
        torch.nn.ReLU(),
        torch.nn.MaxPool2d(2, 2), 
        
        # Classifier
        torch.nn.Flatten(),
        torch.nn.Linear(128 * 3 * 3, 512),
        torch.nn.ReLU(),
        torch.nn.Dropout(0.2),
        torch.nn.Linear(512, SS_BACKEND_MODEL_TRAINING_CLASSES)
    )
    return model

# Train the model
def train_model(model, X_train, y_train, X_val, y_val):

    LOGGER.info("Training model.")

    # Training setup
    device = torch.device("cuda" if torch.cuda.is_available() and SS_BACKEND_MODEL_TRAINING_GPU else "cpu")
    model = model.to(device)
    criterion = torch.nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=SS_BACKEND_MODEL_TRAINING_LR)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=SS_BACKEND_MODEL_TRAINING_LR_FACTOR, patience=SS_BACKEND_MODEL_TRAINING_LR_PATIENCE)

    LOGGER.info(f"Using device: {device}")

    # Keep track of best model
    best_val_loss = float('inf')
    best_model_state = None

    # Training loop
    for epoch in range(SS_BACKEND_MODEL_TRAINING_EPOCHS):
        
        model.train()
        batch_size = SS_BACKEND_MODEL_TRAINING_BATCH

        # Shuffle training data each epoch
        permutation = torch.randperm(len(X_train))
        X_train = X_train[permutation]
        y_train = y_train[permutation]

        running_loss = 0.0

        # Loop with batching to prevent RAM overload
        for i in range(0, len(X_train), batch_size):
            optimizer.zero_grad()

            X_batch = X_train[i:i+batch_size]
            y_batch = y_train[i:i+batch_size]

            # Apply augmentation
            X_batch = augment_transform(X_batch)

            # Move to device
            X_batch = X_batch.to(device)
            y_batch = y_batch.to(device)

            # Forward pass
            outputs = model(X_batch)
            loss_train = criterion(outputs, y_batch)

            # Backward pass and optimization
            loss_train.backward()
            optimizer.step()
            
            # Accumulate loss
            running_loss += loss_train.item() * X_batch.size(0)

        # Calculate average training loss for the epoch
        epoch_loss = running_loss / len(X_train)
        
        # Move validation data to device
        X_val = X_val.to(device)
        y_val = y_val.to(device)

        # Validation step
        model.eval()
        with torch.no_grad():
            out_val = model(X_val)
            loss_val = criterion(out_val, y_val)
        
        val_loss = loss_val.item()
        
        # Step the scheduler based on validation loss
        scheduler.step(val_loss)

        LOGGER.info(
            f"Epoch {epoch+1}: "
            f"train_loss={epoch_loss:.4f} "
            f"val_loss={val_loss:.4f} "
            f"lr={optimizer.param_groups[0]['lr']:.6f}"
        )

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_model_state = model.state_dict()
            LOGGER.info(f"New best model found! val_loss={val_loss:.4f}")

    # Load best model
    if best_model_state is not None:
        model.load_state_dict(best_model_state)
        LOGGER.info(f"Loaded best model with val_loss={best_val_loss:.4f}")

    return model

# Make predictions
def predict(model, X):
    LOGGER.info("Making predictions.")

    model.eval()
    with torch.no_grad():
        outputs = model(X)
        _, predicted = torch.max(outputs, 1)
    return predicted

# Evaluate the model
def evaluate_model(model, X_test, y_test):
    LOGGER.info("Evaluating model.")

    # Move model and data to device
    device = torch.device("cuda" if torch.cuda.is_available() and SS_BACKEND_MODEL_TRAINING_GPU else "cpu")
    model = model.to(device)
    X_test = X_test.to(device)
    y_test = y_test.to(device)

    # Make predictions
    predicted = predict(model, X_test)
    accuracy = (predicted == y_test).float().mean().item()
    LOGGER.info(f"Model accuracy on test set: {accuracy * 100:.2f}%")
    return accuracy

# Save the model to a file
def save_model(model):
    LOGGER.info("Saving model.")

    torch.save(model.state_dict(), SS_BACKEND_MODEL_SAVE_PATH)
    LOGGER.info(f"Model saved to {SS_BACKEND_MODEL_SAVE_PATH}.")

# Model function
def model():
    X, y = load_training_data()
    X_train, y_train, X_val, y_val, X_test, y_test = split_data(X, y)
    
    model_instance = create_model()

    # Load existing weights if available
    if os.path.exists(SS_BACKEND_MODEL_SAVE_PATH):
        LOGGER.info(f"Loading existing model from {SS_BACKEND_MODEL_SAVE_PATH}")
        try:
            model_instance.load_state_dict(torch.load(SS_BACKEND_MODEL_SAVE_PATH))
        except Exception as e:
            LOGGER.warning(f"Could not load existing model: {e}")
            
    trained_model = train_model(model_instance, X_train, y_train, X_val, y_val)
    evaluate_model(trained_model, X_test, y_test)
    save_model(trained_model)