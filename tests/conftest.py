import os
from io import BytesIO

import pytest

os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ.setdefault("FLASK_ENV", "development")
os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL", "sqlite://")

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import Customer, Order, User, hash_password  # noqa: E402


@pytest.fixture
def app():
    app = create_app()
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False, MAIL_SUPPRESS_SEND=True)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def make_user(email, password="Passw0rd!", name="Someone"):
    user = User(name=name, email=email, password_hash=hash_password(password))
    db.session.add(user)
    db.session.commit()
    return user


def login(client, email, password="Passw0rd!"):
    return client.post("/login", data={"email": email, "password": password}, follow_redirects=False)


def make_customer(user, email, name="Customer"):
    customer = Customer(user_id=user.id, name=name, email=email)
    db.session.add(customer)
    db.session.commit()
    return customer


def make_order(customer, number, price=10.0, quantity=1, status="pending"):
    order = Order(order_number=number, customer_id=customer.id, product="Widget",
                  quantity=quantity, price=price, status=status)
    db.session.add(order)
    db.session.commit()
    return order


def upload(client, path, filename, content: str):
    return client.post(
        path,
        data={"data_file": (BytesIO(content.encode()), filename)},
        content_type="multipart/form-data",
    )


@pytest.fixture
def alice(app):
    return make_user("alice@example.com", name="Alice")


@pytest.fixture
def bob(app):
    return make_user("bob@example.com", name="Bob")


@pytest.fixture
def alice_client(client, alice):
    login(client, alice.email)
    return client
