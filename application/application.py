"""Saffron - recipe sharing application.

Flask app that stores recipe data in DynamoDB and recipe photos in S3.
Configuration is injected via environment variables.
"""

import os
import uuid
from datetime import datetime, timezone

import boto3
from botocore.exceptions import ClientError
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")
RECIPES_TABLE = os.environ.get("RECIPES_TABLE", "saffron-recipes")
S3_BUCKET = os.environ.get("S3_BUCKET", "saffron-recipe-images")
PORT = int(os.environ.get("PORT", "8000"))
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
CATEGORIES = ["Breakfast", "Soup", "Main Course", "Dessert", "Salad", "Drink"]

application = Flask(__name__)
application.secret_key = os.environ.get("SECRET_KEY", "saffron-dev-secret")

dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
table = dynamodb.Table(RECIPES_TABLE)
s3 = boto3.client("s3", region_name=AWS_REGION)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def image_url(image_key):
    """Presigned URL so images work even with S3 public access blocked."""
    if not image_key:
        return None
    try:
        return s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": S3_BUCKET, "Key": image_key},
            ExpiresIn=3600,
        )
    except ClientError:
        return None


@application.route("/health")
def health():
    """Lightweight health check endpoint for ECS and ALB target groups."""
    return jsonify({"status": "ok"}), 200


@application.route("/")
def index():
    recipes = table.scan().get("Items", [])
    recipes.sort(key=lambda r: r.get("created_at", ""), reverse=True)
    for recipe in recipes:
        recipe["image_url"] = image_url(recipe.get("image_key"))
    return render_template("index.html", recipes=recipes, categories=CATEGORIES)


@application.route("/recipe/<recipe_id>")
def recipe_detail(recipe_id):
    item = table.get_item(Key={"id": recipe_id}).get("Item")
    if not item:
        flash("Recipe not found.", "error")
        return redirect(url_for("index"))
    item["image_url"] = image_url(item.get("image_key"))
    return render_template("recipe.html", recipe=item)


@application.route("/add", methods=["GET", "POST"])
def add_recipe():
    if request.method == "GET":
        return render_template("add.html", categories=CATEGORIES)

    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()
    ingredients = request.form.get("ingredients", "").strip()
    instructions = request.form.get("instructions", "").strip()

    if not title or not ingredients or not instructions:
        flash("Title, ingredients and instructions are required.", "error")
        return render_template("add.html", categories=CATEGORIES, form=request.form)

    recipe_id = str(uuid.uuid4())
    image_key = None

    image = request.files.get("image")
    if image and image.filename:
        if not allowed_file(image.filename):
            flash("Image must be png, jpg, jpeg, gif or webp.", "error")
            return render_template("add.html", categories=CATEGORIES, form=request.form)
        filename = secure_filename(image.filename)
        image_key = f"recipes/{recipe_id}/{filename}"
        try:
            s3.upload_fileobj(
                image,
                S3_BUCKET,
                image_key,
                ExtraArgs={"ContentType": image.content_type or "image/jpeg"},
            )
        except ClientError:
            flash("Could not upload the image to S3.", "error")
            return render_template("add.html", categories=CATEGORIES, form=request.form)

    table.put_item(
        Item={
            "id": recipe_id,
            "title": title,
            "author": author or "Anonymous",
            "category": category or "Main Course",
            "description": description,
            "ingredients": ingredients,
            "instructions": instructions,
            "image_key": image_key,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
    )
    flash("Recipe shared, thank you!", "success")
    return redirect(url_for("recipe_detail", recipe_id=recipe_id))


@application.route("/recipe/<recipe_id>/delete", methods=["POST"])
def delete_recipe(recipe_id):
    item = table.get_item(Key={"id": recipe_id}).get("Item")
    if item:
        if item.get("image_key"):
            try:
                s3.delete_object(Bucket=S3_BUCKET, Key=item["image_key"])
            except ClientError:
                pass
        table.delete_item(Key={"id": recipe_id})
        flash("Recipe deleted.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    application.run(host="0.0.0.0", port=PORT, debug=False)
