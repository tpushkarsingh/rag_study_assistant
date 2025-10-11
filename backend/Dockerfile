# Use a slim Python image for smaller size
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file and install dependencies
COPY ./app/requirements.txt /app/
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy the rest of the application code
COPY ./app /app

# The command is defined in docker-compose.yml, but this is a good practice
# CMD ["python", "app/main.py"]