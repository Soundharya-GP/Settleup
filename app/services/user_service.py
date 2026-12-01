from werkzeug.security import generate_password_hash

from app.models.user import User
from app.repositories import user_repository


class EmailAlreadyExistsError(Exception):
    pass


class UserNotFoundError(Exception):
    pass

class PasswordWeakError(Exception):
    pass

def register_user(name, email, password):
    email = email.strip().lower()
    existing_user = user_repository.find_by_email(email)
    if existing_user is not None:
        raise EmailAlreadyExistsError("Email is already registered")
    if len(password) < 8:
        raise PasswordWeakError("Password is less than 8 characters")

    password_hash = generate_password_hash(password)
    new_user = User(
        name=name,
        email=email,
        password_hash=password_hash,
    )
    return user_repository.save(new_user)


def get_user(user_id):
    user = user_repository.find_by_id(user_id)
    if user is None:
        raise UserNotFoundError("User not found")
    return user


def get_all_users():
    return user_repository.find_all()
