# Dockerfile for Linda Raschke Trading Bot
FROM python:3.11-slim

# TA-Lib wheels bundle the C library, so nothing has to be compiled here.
# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create logs directory
RUN mkdir -p logs

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run the bot
CMD ["python", "main.py"]

