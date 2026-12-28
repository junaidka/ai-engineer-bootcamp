# Start from an official image with Python 3.14 on a small Linux system
FROM python:3.14-slim

# All following commands run inside /app in the container
WORKDIR /app

# Install packages first, so Docker can reuse this layer when only code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY Phase1/ ./Phase1/

# Run as a normal user, not as root (administrator)
RUN useradd --create-home appuser
USER appuser

# The port the API listens on
EXPOSE 8000

# The command that starts the API when the container starts
CMD ["uvicorn", "api:app", "--app-dir", "Phase1", "--host", "0.0.0.0", "--port", "8000"]