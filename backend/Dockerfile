
# you will also find guides on how best to write your Dockerfile

FROM python:3.13-slim

WORKDIR /app

# Copy the requirements file
COPY  requirements.txt .

# Install the dependencies
RUN  pip install --no-cache-dir -r requirements.txt

# Copy the backend application code
COPY app ./app

# Expose the port the app runs on
EXPOSE 7860

#  Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
