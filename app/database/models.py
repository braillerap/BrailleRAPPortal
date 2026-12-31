from datetime import datetime
from flask_login import UserMixin,LoginManager
from werkzeug.security import check_password_hash, generate_password_hash
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
login_manager = LoginManager()

USER_ROLE = "user"
ADMIN_ROLE = "admin"

class User(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), )
    role = db.Column(db.String(20), nullable=False, default=USER_ROLE)  # "user" or "admin"
    is_active_account = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    theme = db.Column(db.String(40), nullable=False, default="normal")
    lang = db.Column(db.String(8), nullable=False, default="en")
    
    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    @property
    def is_admin(self) -> bool:
        return self.role == ADMIN_ROLE

    # Flask-Login use is_active to check if user is enabled
    @property
    def is_active(self) -> bool:
        return self.is_active_account

    def __repr__(self) -> str:
        return f"<User {self.username}>"

class AppOption(db.Model) :
    __tablename__ = "options"
    id = db.Column(db.Integer, primary_key=True)
    idUser = db.Column(db.Integer, nullable=False)
    service = db.Column(db.String(80), nullable=False, default="")
    jsonoption = db.Column(db.String(16384), nullable=False, default="")

    @property
    def __repr__(self) -> str:
        return f"<Option {self.id} {self.idUser} {self.service}, {self.jsonoption}>"
