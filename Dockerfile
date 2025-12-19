# Gebruik Python 3.11 als base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Kopieer requirements
COPY backend/requirements.txt .

# Installeer dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Kopieer applicatie code
COPY backend/ .

# Expose poort 5000
EXPOSE 5000

# Set environment variabelen
ENV FLASK_APP=app.py
ENV PYTHONUNBUFFERED=1

# Start de applicatie
CMD ["python", "app.py"]
