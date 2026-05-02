# Use an official Python image
FROM python:3.11

# Set working directory in the container
WORKDIR /app

# Copy the project's requirements file to the container
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire project into the container
COPY . .

# Expose the port the app runs on
EXPOSE 3334

# Run the command to start Flask
CMD ["flask", "run", "--host=0.0.0.0"]