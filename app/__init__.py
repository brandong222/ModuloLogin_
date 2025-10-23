from flask import Flask, render_template
from config import Config
from .models import db, User  # asegúrate de importar User
from flask_jwt_extended import JWTManager

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["JWT_SECRET_KEY"] = Config.SECRET_KEY

    db.init_app(app)
    jwt = JWTManager(app)

    from .routes import api
    app.register_blueprint(api)

    # Crear la base de datos y el usuario admin automáticamente
    with app.app_context():
        db.create_all()

       

    # Vista simple para mostrar las rutas API
    @app.route('/')
    def index():
        return render_template('index.html')

    return app
