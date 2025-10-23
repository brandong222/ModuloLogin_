from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from .models import db, User

api = Blueprint('api', __name__)

# --------------------------
# REGISTRO
# --------------------------
@api.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    email = data.get("email")

    if not username or not password or not email:
        return jsonify({"error": "Faltan campos"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Usuario ya existe"}), 409

    hashed_pass = generate_password_hash(password)
    new_user = User(username=username, password=hashed_pass, email=email)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": f"Usuario {username} creado"}), 201


# --------------------------
# LOGIN (genera JWT)
# --------------------------
@api.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    user = User.query.filter_by(username=username).first()

    if not user or not check_password_hash(user.password, password):
        return jsonify({"error": "Credenciales inválidas"}), 401

    token = create_access_token(identity=user.id)

    return jsonify({
        "message": "Inicio de sesión exitoso",
        "token": token,
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
    })


# --------------------------
# RUTA PROTEGIDA (solo con token)
# --------------------------
@api.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "created_at": user.created_at
    })


# --------------------------
# LISTA DE USUARIOS (solo admin en desarrollo)
# --------------------------
@api.route('/users', methods=['GET'])
@jwt_required()
def list_users():
    users = User.query.all()
    return jsonify([
        {"id": u.id, "username": u.username, "email": u.email}
        for u in users
    ])
