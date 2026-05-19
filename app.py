from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# -----------------------------
# FAKE MEMORY DATA (NO DATABASE REQUIRED FOR YOUR PDF)
# -----------------------------

users = []
recipes = []
favorites = []
likes = []

current_user = None

# -----------------------------
# HELPERS
# -----------------------------

def success(data=None, message="OK", status=200):
    return jsonify({
        "message": message,
        "data": data
    }), status

def error(message="Error", status=400):
    return jsonify({
        "message": message
    }), status

# -----------------------------
# AUTH
# -----------------------------

@app.post("/api/register")
def register():
    data = request.json
    users.append(data)
    return success(data, "User registered", 201)

@app.post("/api/login")
def login():
    global current_user
    data = request.json

    for u in users:
        if u.get("email") == data.get("email"):
            current_user = u
            return success(u, "Login success")

    return error("Invalid credentials", 401)

@app.post("/api/logout")
def logout():
    global current_user
    current_user = None
    return success(message="Logged out")

# -----------------------------
# RECIPES CRUD
# -----------------------------

@app.get("/api/recipes")
def get_recipes():
    return success(recipes)

@app.post("/api/recipes")
def create_recipe():
    if not current_user:
        return error("Login required", 401)

    data = request.json
    data["id"] = len(recipes) + 1
    data["author"] = current_user["email"]

    recipes.append(data)
    return success(data, "Recipe created", 201)

@app.put("/api/recipes/<int:id>")
def update_recipe(id):
    if not current_user:
        return error("Login required", 401)

    for r in recipes:
        if r["id"] == id:
            r.update(request.json)
            return success(r, "Updated")

    return error("Not found", 404)

@app.delete("/api/recipes/<int:id>")
def delete_recipe(id):
    if not current_user:
        return error("Login required", 401)

    global recipes
    recipes = [r for r in recipes if r["id"] != id]

    return success(message="Deleted")

# -----------------------------
# LIKES
# -----------------------------

@app.post("/api/recipes/<int:id>/like")
def like_recipe(id):
    if not current_user:
        return error("Login required", 401)

    for l in likes:
        if l["user"] == current_user["email"] and l["recipe"] == id:
            return error("Already liked", 409)

    likes.append({"user": current_user["email"], "recipe": id})
    return success(message="Liked", status=201)

# -----------------------------
# FAVORITES
# -----------------------------

@app.post("/api/recipes/<int:id>/favorite")
def favorite_recipe(id):
    if not current_user:
        return error("Login required", 401)

    favorites.append({"user": current_user["email"], "recipe": id})
    return success(message="Favorited", status=201)

# -----------------------------
# RUN
# -----------------------------

if __name__ == "__main__":
    app.run(debug=True)