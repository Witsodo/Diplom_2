import allure
from urls import REGISTER, LOGIN

@allure.feature("Логин пользователя")
@allure.story("Вход под существующим пользователем")
def test_login_success(http, unique_user_data, cleanup_user):
    #создаём юзера
    http.post(REGISTER, json=unique_user_data, timeout=30)
    #авторизуемся
    response = http.post(LOGIN, json={
        "email": unique_user_data["email"],
        "password": unique_user_data["password"]
    }, timeout=30)

    allure.attach(str(response.status_code), "HTTP status", allure.attachment_type.TEXT)
    allure.attach(response.text, "Response JSON", allure.attachment_type.JSON)

    body = response.json()
    assert response.status_code in (200, 201)
    assert body.get("success") is True
    assert body["user"]["email"] == unique_user_data["email"]
    assert body["accessToken"].startswith("Bearer ")
    assert body["refreshToken"]

@allure.feature("Логин пользователя")
@allure.story("Вход с неверным логином и паролем")
def test_login_invalid_credentials(http):
    response = http.post(LOGIN, json={
        "email": "wrong@example.com",
        "password": "wrongpassword"
    }, timeout=30)

    allure.attach(str(response.status_code), "HTTP status", allure.attachment_type.TEXT)
    allure.attach(response.text, "Response JSON", allure.attachment_type.JSON)

    body = response.json()
    assert response.status_code == 401
    assert body.get("success") is False
    assert body.get("message") == "email or password are incorrect"
