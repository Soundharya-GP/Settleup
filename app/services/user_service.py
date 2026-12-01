from werkzeug.security import generate_password_hash

from app.models.user import User
from app.repositories import user_repository


class EmailAlreadyExistsError(Exception):
    pass


def register_user(name, email, password):
    existing_user = user_repository.find_by_email(email)
    if existing_user is not None:
        raise EmailAlreadyExistsError("Email is already registered")

    password_hash = generate_password_hash(password)
    new_user = User(
        name=name,
        email=email,
        password_hash=password_hash,
    )
    return user_repository.save(new_user)
