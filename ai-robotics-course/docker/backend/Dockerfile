# Use NVIDIA PyTorch base image for GPU support
FROM pytorch/pytorch:2.1.0-cuda11.8-devel

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        curl \
        software-properties-common \
        git \
        postgresql-client \
        python3-dev \
        python3-pip \
        python3-venv \
        libpq-dev \
        ros-humble-ros-base \
    && rm -rf /var/lib/apt/lists/*

# Set up ROS 2 environment
SHELL ["/bin/bash", "-c"]
RUN source /opt/ros/humble/setup.bash

# Set work directory
WORKDIR /app

# Install Python dependencies
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy project
COPY . /app/

# Expose port
EXPOSE 8000

# Run the application
CMD ["python", "backend/src/api/server.py"]