from datetime import datetime
try:
    from werkzeug.security import generate_password_hash, check_password_hash
except Exception:
    import hashlib
    def generate_password_hash(p):
        return hashlib.sha256(p.encode()).hexdigest()
    def check_password_hash(h, p):
        return h == hashlib.sha256(p.encode()).hexdigest()

try:
    from flask_login import UserMixin
except Exception:
    class UserMixin:
        pass

from . import db, login_manager


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    profiles = db.relationship('Profile', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    email = db.Column(db.String(120))
    data = db.Column(db.Text)  # JSON string of the full profile
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))