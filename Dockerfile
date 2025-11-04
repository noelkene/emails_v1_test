# Dockerfile for deploying Streamlit app to Cloud Run
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code (Cloud Run version that calls agent service)
COPY streamlit_app_cloudrun.py streamlit_app.py

# Expose Streamlit port
ENV PORT=8080
ENV STREAMLIT_SERVER_PORT=8080
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Run Streamlit
CMD streamlit run streamlit_app.py --server.port=$PORT --server.address=0.0.0.0
