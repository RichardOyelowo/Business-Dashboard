from app.extensions import db
from app.models import User
from tests.conftest import login, make_user


def test_signup_creates_user_and_logs_in(client):
    response = client.post("/signup", data={
        "name": "New User", "email": "New@Example.com", "password": "Passw0rd!",
    })
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard")
    user = User.query.filter_by(email="new@example.com").one()
    assert user.password_hash != "Passw0rd!"


def test_signup_rejects_weak_password(client):
    response = client.post("/signup", data={
        "name": "New User", "email": "weak@example.com", "password": "password",
    })
    assert response.status_code == 200
    assert User.query.count() == 0


def test_signup_rejects_duplicate_email(client, alice):
    response = client.post("/signup", data={
        "name": "Other", "email": alice.email, "password": "Passw0rd!",
    })
    assert response.status_code == 200
    assert User.query.count() == 1


def test_login_wrong_password_stays_on_login(client, alice):
    response = login(client, alice.email, "WrongPass1!")
    assert response.status_code == 200
    assert client.get("/dashboard").status_code == 302


def test_login_is_case_insensitive_on_email(client, alice):
    response = login(client, "ALICE@example.com")
    assert response.status_code == 302
    assert client.get("/dashboard").status_code == 200


def test_logout_requires_post_and_clears_session(alice_client):
    assert alice_client.get("/logout").status_code == 405
    assert alice_client.post("/logout").status_code == 302
    assert alice_client.get("/dashboard").status_code == 302


def test_protected_pages_redirect_anonymous_users(client):
    for path in ["/dashboard", "/customers/", "/orders/", "/imports/"]:
        response = client.get(path)
        assert response.status_code == 302, path
        assert response.headers["Location"].endswith("/login")


def test_reset_token_round_trip(app, client, alice):
    from itsdangerous import URLSafeTimedSerializer
    token = URLSafeTimedSerializer(app.secret_key).dumps(alice.id, salt="password-reset-salt")
    response = client.post(f"/reset_password/{token}", data={
        "password": "N3wPass!x", "confirmation": "N3wPass!x",
    })
    assert response.status_code == 200
    assert login(client, alice.email, "N3wPass!x").status_code == 302


def test_reset_with_bad_token_does_not_change_anything(client, alice):
    before = alice.password_hash
    response = client.post("/reset_password/not-a-token", data={
        "password": "N3wPass!x", "confirmation": "N3wPass!x",
    })
    assert response.status_code == 200
    assert db.session.get(User, alice.id).password_hash == before
