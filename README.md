# Saffron 🍲 — AWS ECS Deployment

**Author:** Sahra Naz Tok  
**Project title:** Saffron  
**Live application:** http://saffron-alb-1317037299.us-east-1.elb.amazonaws.com

---

## 1. Description of the application

Saffron is a recipe sharing web application. Users can browse a public
collection of recipes, view recipe details (ingredients, step-by-step
instructions, and photo), share new recipes with image uploads, and delete
recipes (removing both the database record and stored photo).

| Page / Endpoint | Route | Purpose |
|-----------------|-------|---------|
| Home | `/` | Lists all shared recipes as cards with photos |
| Recipe details | `/recipe/<id>` | Full recipe: ingredients, instructions, photo, delete button |
| Share a recipe | `/add` | Form to add a new recipe with an image upload |
| Health check | `/health` | Container/load-balancer health probe |

## 2. Architecture

The application is containerized with **Docker** (`python:3.12-slim` + **Flask** + **gunicorn**), stored in **Amazon ECR**, and deployed on **AWS ECS (Fargate)**.

```mermaid
flowchart LR
    U[User browser] -->|HTTP| ALB[Application Load Balancer / Public Endpoint]
    ALB --> ECS[AWS ECS Fargate\nDocker container + gunicorn\nFlask application]
    ECS -->|boto3| DDB[(Amazon DynamoDB\ntable: saffron-recipes)]
    ECS -->|boto3 upload/delete| S3[(Amazon S3 bucket\nprivate photo storage)]
    U -->|presigned URL GET| S3
```

- **Compute:** Containerized Flask + gunicorn app running on **AWS ECS (Fargate)**.
- **Registry:** Container image built from root `Dockerfile` and pushed to **Amazon ECR**.
- **Cloud Database:** Recipe metadata stored in **Amazon DynamoDB** (`RECIPES_TABLE`).
- **Object Storage:** Recipe images stored in a private **Amazon S3** bucket (`S3_BUCKET`) and served via presigned URLs.
- **Configuration:** All runtime configuration (`AWS_REGION`, `RECIPES_TABLE`, `S3_BUCKET`, `SECRET_KEY`, `PORT`) is injected via **ECS environment variables** (or AWS Secrets Manager).

## 3. Repository layout

- `Dockerfile`, `.dockerignore` — Container build definition for the Flask application
- `application/` — Flask application source code, templates, stylesheet, and `requirements.txt`
- `infrastructure/` — AWS resource provisioning script and ECS task definition template
