# Sudoku Solver (Deep Learning + Computer Vision)

An end-to-end web application that reads a Sudoku puzzle from an uploaded image, extracts digits with a PyTorch CNN, and solves the puzzle in the browser.

## Highlights

- **Image-to-grid inference**: OpenCV-based preprocessing + digit recognition via a trained PyTorch CNN.
- **Interactive UI**: React + Vite frontend with a single editable grid and instant solving.
- **API-first backend**: FastAPI endpoint for image upload and prediction.

## Tech Stack

- **Backend**: Python, FastAPI, PyTorch, TorchVision, OpenCV
- **Frontend**: React, Vite, TailwindCSS
- **Dev/Ops**: Make, Docker Compose (optional)

## Repository Layout

- `backend/`: FastAPI server, training code, prediction pipeline
- `frontend/`: React UI (Vite)
- `documents/`: course/project writeups

## Quickstart (Local)

### Prerequisites

- Python 3.9+ recommended
- Node.js 18+ recommended

### 1) Create a virtual environment (recommended)

```bash
cd "GHUpload/Sudoku-Solver"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Install frontend dependencies

```bash
cd frontend
npm install
```

### 3) Run the full app (frontend + backend)

From the repo root:

```bash
cd ..
make run
```

- Frontend runs on `http://localhost:8080`
- Backend runs on `http://localhost:8000`

To stop local services:

```bash
make kill
```

## Backend: Data + Model

The backend includes commands to download datasets and train the digit model.

```bash
cd "GHUpload/Sudoku-Solver"
make backend-data
make backend-model
```

Notes:

- The trained weights are stored at `backend/src/model/model.pth` (path configured in `backend/src/env.py`).
- Training can be compute-intensive; adjust batch sizes/epochs in `backend/src/env.py` if needed.

## API

### `POST /api/predict`

Upload a Sudoku image and receive an 81-character digit string.

- **Request**: `multipart/form-data` with field `file` (PNG/JPG)
- **Response**:

```json
{ "prediction": "530070000600195000098000060800060003400803001700020006060000280000419005000080079" }
```

Frontend configuration for the backend URL lives in `frontend/src/env.js`.

## Docker (Optional)

Run everything with Docker Compose:

```bash
cd "GHUpload/Sudoku-Solver"
make up
```

Stop containers:

```bash
make down
```

## Troubleshooting

- **CORS errors**: update `SS_BACKEND_FRONTEND_URLS` in `backend/src/env.py`.
- **Prediction fails / empty output**: ensure the model weights exist at `backend/src/model/model.pth` and that `make backend-model` completed.
- **Port conflicts**: update ports in `.env` (frontend `SS_FRONTEND_PORT`, backend `SS_BACKEND_PORT`).

## Authors

- Matthieu Fouliard
- Jeffery Liang
- Chetas Parekh
