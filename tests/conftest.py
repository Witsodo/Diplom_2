import time
import pytest
import requests
import random

@pytest.fixture(scope="session")
def base_url():

    return "https://stellarburgers.nomoreparties.site"

@pytest.fixture(scope="session")
def endpoints(base_url):

    return {
        "register": f"{base_url}/api/auth/register",
        "login": f"{base_url}/api/auth/login",
        "ingredients": f"{base_url}/api/ingredients",
        "orders": f"{base_url}/api/orders",
    }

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
def auth_headers(http, endpoints, unique_user_data):

    # регается
    http.post(endpoints["register"], json=unique_user_data, timeout=30)
    # логинится
    resp = http.post(endpoints["login"], json={
        "email": unique_user_data["email"],
        "password": unique_user_data["password"]
    }, timeout=30)
    token = resp.json()["accessToken"]
    #забирает токен для дальнейшего использования
    return {"Authorization": token, "Content-Type": "application/json"}
