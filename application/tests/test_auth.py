"""Tests for registration, login, and logout."""

from extensions import db
from models import User


def test_user_registration(client):

    response = client.post(
        "/auth/register",
        data={
            "username": "testuser",
            "email": "test@example.com",
            "password": "TestPassword123",
            "confirm_password": "TestPassword123"
        }
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/auth/login")

    user = User.query.filter_by(
        email="test@example.com"
    ).first()

    assert user is not None
    assert user.username == "testuser"
    assert user.check_password("TestPassword123")

def test_registration_rejects_short_password(client):

    response = client.post(
        "/auth/register",
        data={
            "username": "shortpass",
            "email": "short@example.com",
            "password": "123",
            "confirm_password": "123"
        }
    )

    assert response.status_code == 302

    user = User.query.filter_by(
        email="short@example.com"
    ).first()

    assert user is None

def test_user_login(client):

    user = User(
        username="loginuser",
        email="login@example.com",
        role="customer"
    )

    user.set_password("LoginPassword123")

    db.session.add(user)
    db.session.commit()

    response = client.post(
        "/auth/login",
        data={
            "email": "login@example.com",
            "password": "LoginPassword123"
        }
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")

def test_login_rejects_wrong_password(client):

    user = User(
        username="wrongpassuser",
        email="wrongpass@example.com",
        role="customer"
    )

    user.set_password("CorrectPassword123")

    db.session.add(user)
    db.session.commit()

    response = client.post(
        "/auth/login",
        data={
            "email": "wrongpass@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/auth/login")

def test_user_logout(client):

    user = User(
        username="logoutuser",
        email="logout@example.com",
        role="customer"
    )

    user.set_password("LogoutPassword123")

    db.session.add(user)
    db.session.commit()

    client.post(
        "/auth/login",
        data={
            "email": "logout@example.com",
            "password": "LogoutPassword123"
        }
    )

    response = client.post("/auth/logout")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
