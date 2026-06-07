FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

ENV GOOGLE_CLOUD_PROJECT="project-4bcb5f6a-62aa-4fad-817"
ENV GOOGLE_CLOUD_LOCATION="us-central1"
ENV GOOGLE_GENAI_USE_VERTEXAI="true"

EXPOSE 8000
CMD ["adk", "web", "--host", "0.0.0.0", "--port", "8000", "."]
