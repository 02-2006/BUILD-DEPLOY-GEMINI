FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Set environment variables for production Cloud Run
ENV HOST=0.0.0.0
ENV PORT=8080

# Cloud run uses python -m uvicorn ... instead of uvicorn command directly
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
