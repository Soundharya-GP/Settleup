from app.extensions import db
from app.models.user import User


def find_by_email(email):
    return User.query.filter_by(email=email).first()


def find_by_id(user_id):
    return db.session.get(User, user_id)


def find_all():
    return User.query.all()


def save(user):
    try:
        db.session.add(user)
        db.session.commit()
        return user
    except Exception:
        db.session.rollback()
        raise
