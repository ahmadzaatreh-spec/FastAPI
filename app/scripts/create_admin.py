from getpass import getpass

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User, Role
from app.repositories.users import UserRepository
from app.schemas.auth import SignupRequest


def create_admin() -> None:

    name = input("Admin name: ")
    email = input("Admin email: ")
    password = getpass("Admin password: ")
    confirm_password = getpass("Confirm password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return

    try:
        data = SignupRequest(
            name=name,
            email=email,
            password=password
        )
    except ValidationError:
        print("Invalid name, email or password.")
        return

    with SessionLocal() as db:

        repository = UserRepository(db)

        if repository.get_by_email(data.email):
            print("Email already registered.")
            return

        admin = User(
            name=data.name,
            email=data.email,
            password_hash=hash_password(data.password),
            role=Role.ADMIN,
            is_active=True
        )

        try:
            repository.create(admin)
            db.commit()
            print("Admin created successfully.")

        except IntegrityError:
            db.rollback()
            print("Could not create admin: database conflict.")


if __name__ == "__main__":
    create_admin()