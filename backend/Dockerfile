FROM python:3.12

WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install requirements
RUN pip install -r requirements.txt

# Copy le code
COPY ./src .

# Run backend
CMD ["python", "main.py"]