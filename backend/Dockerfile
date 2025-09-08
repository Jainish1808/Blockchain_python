# Use an official Python runtime as a parent image
FROM python:3.9-slim

# Install node and npm
RUN apt-get update && apt-get install -y curl && \
    curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && \
    apt-get install -y nodejs && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container at /app
COPY ./requirements.txt /app/

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the package.json and .gitignore to the contracts directory
COPY ../contracts/package.json /app/contracts/

# Make port 8000 available to the world outside this container
EXPOSE 8000
