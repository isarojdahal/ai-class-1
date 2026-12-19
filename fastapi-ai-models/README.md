# FastAPI AI Models API

Simple FastAPI project exposing a health check route (`/ping`) and an AI models catalog route (`/models`), with interactive Swagger UI documentation at `/docs`.

## Setup & Run

```bash
cd fastapi-ai-models
uv sync
uv run uvicorn main:app --reload
```

Server runs at http://127.0.0.1:8000 (Swagger UI: http://127.0.0.1:8000/docs, OpenAPI JSON: http://127.0.0.1:8000/openapi.json).

## Run with Docker

### Using Docker Compose

```bash
cd fastapi-ai-models
docker compose up --build -d
```

Stop the container:

```bash
docker compose down
```

### Using Docker CLI

```bash
cd fastapi-ai-models
docker build -t fastapi-ai-models .
docker run --rm -p 8000:8000 --name fastapi-ai-models fastapi-ai-models
```

Once running, the API is available at http://127.0.0.1:8000 (Swagger UI: http://127.0.0.1:8000/docs).

## CI/CD Deployment (GitHub Actions + Docker Hub + AWS EC2)

The workflow at [`.github/workflows/deploy-fastapi-ai-models.yml`](../.github/workflows/deploy-fastapi-ai-models.yml) automatically:
1. Builds and pushes the Docker image (`:latest` and `:<commit-sha>`) to Docker Hub on every push to `main` touching `fastapi-ai-models/**` (or manually via **Actions -> Run workflow**).
2. SSHs into your AWS EC2 instance, logs into Docker Hub, pulls the newly pushed image, restarts the `fastapi-ai-models` container on port `8000`, and verifies `/ping`.

### Required GitHub Repository Secrets

Add these in **GitHub -> Settings -> Secrets and variables -> Actions**:

| Secret | Description |
| --- | --- |
| `DOCKERHUB_USERNAME` | Your Docker Hub username |
| `DOCKERHUB_TOKEN` | Docker Hub Personal Access Token (with Read & Write permissions) |
| `AWS_EC2_HOST` | Public IPv4 address or public DNS of your EC2 instance |
| `AWS_EC2_USER` | SSH username on EC2 (e.g., `ubuntu` for Ubuntu, `ec2-user` for Amazon Linux) |
| `AWS_EC2_SSH_KEY` | Full contents of your EC2 private `.pem` key |

### AWS EC2 Prerequisites

1. **Install Docker** on the EC2 instance and allow your SSH user to run Docker without `sudo`:
   ```bash
   sudo usermod -aG docker $USER
   ```
2. **Security Group inbound rules**:
   - Port `22` (SSH) open for GitHub Actions deployment
   - Port `8000` (Custom TCP) open to access the API at `http://<AWS_EC2_HOST>:8000/docs`
3. If your EC2 instance uses ARM64 (Graviton), add `platforms: linux/amd64,linux/arm64` to the `docker/build-push-action` step in the workflow.

## API Endpoints

### `GET /ping`

Health check endpoint confirming the API is running.

**Response (`200 OK`):**
```json
{
  "message": "api is working"
}
```

### `GET /models`

Returns the list of AI models with provider and category metadata.

**Response (`200 OK`):**
```json
{
  "count": 7,
  "models": [
    {
      "id": "gemini-3.5-flash-lite",
      "name": "Gemini 3.5 Flash-Lite",
      "provider": "Google",
      "category": "LLM"
    }
  ]
}
```
