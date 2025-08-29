import time
import pytest
import requests
import random
from urls import REGISTER, LOGIN, INGREDIENTS, ORDERS, DELETE_USER

@pytest.fixture(scope="session")
def http():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    yield s
    s.close()

# Уникальный email через timestamp + random
@pytest.fixture()
def unique_user_data():

    ts = int(time.time())
    rnd = random.randint(1000, 9999)

    return {
        "email": f"autotest_{ts}_{rnd}@example.com",
        "password": "Password123!",
        "name": f"User_{ts}_{rnd}"
    }

@pytest.fixture()
def auth_headers(http, unique_user_data):

    # регается
    http.post(REGISTER, json=unique_user_data, timeout=30)
    # логинится
    resp = http.post(LOGIN, json={
        "email": unique_user_data["email"],
        "password": unique_user_data["password"]
    }, timeout=30)
    token = resp.json()["accessToken"]
    #забирает токен для дальнейшего использования
    return {"Authorization": token, "Content-Type": "application/json"}

@pytest.fixture()
def cleanup_user(http, auth_headers):
    yield

    http.delete(DELETE_USER, headers=auth_headers, timeout=30)

@pytest.fixture()
def cleanup_user_manual_for_register(http):
    data = {"token": None}  # контейнер для токена
    yield data  # тест выполняется
    token = data.get("token")
    if token:
        http.delete(DELETE_USER, headers={"Authorization": token, "Content-Type": "application/json"}, timeout=30)
