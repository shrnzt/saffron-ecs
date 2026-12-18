# Saffron – application

Flask web application for sharing recipes, containerized for AWS ECS.

## Pages & Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Lists all shared recipes as cards with photos |
| `/recipe/<id>` | GET | Full recipe: ingredients, instructions, photo, delete button |
| `/add` | GET, POST | Form to add a new recipe with an image upload |
| `/recipe/<id>/delete` | POST | Deletes a recipe and its photo from S3 |
| `/health` | GET | Lightweight health check endpoint (`{"status": "ok"}`) |

## AWS services used

- **DynamoDB** – table (`RECIPES_TABLE`, partition key `id`) stores recipe records.
- **S3** – bucket (`S3_BUCKET`) stores uploaded photos under `recipes/<recipe-id>/<filename>`. Images are served via presigned URLs so the bucket stays private.

## Configuration (environment variables)

| Variable | Default | Description |
|----------|---------|-------------|
| `AWS_REGION` | `us-east-1` | AWS region of DynamoDB and S3 |
| `RECIPES_TABLE` | `saffron-recipes` | DynamoDB table name |
| `S3_BUCKET` | `saffron-recipe-images` | S3 bucket for photos |
| `SECRET_KEY` | dev fallback | Flask session secret |
| `PORT` | `8000` | HTTP listening port |

## Run locally with Docker

```bash
docker build -t saffron:latest ..
docker run -p 8000:8000 \
  -e AWS_REGION=us-east-1 \
  -e RECIPES_TABLE=saffron-recipes \
  -e S3_BUCKET=<your-bucket-name> \
  -e SECRET_KEY=<your-secret> \
  saffron:latest
```
