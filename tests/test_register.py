import pytest
import allure
from urls import REGISTER

@allure.feature("Создание пользователя")
@allure.story("Создание уникального пользователя")
def test_register_unique_user_success(http, unique_user_data, cleanup_user_manual_for_register):

    response = http.post(REGISTER, json=unique_user_data, timeout=30)

    #передаю токен для удаления юзера фикстурой после теста
    cleanup_user_manual_for_register["token"] = response.json().get("accessToken")

    allure.attach(str(response.status_code), "HTTP status", allure.attachment_type.TEXT)
    allure.attach(response.text, "Response JSON", allure.attachment_type.JSON)

    body = response.json()
    assert response.status_code in (200, 201)
    assert body.get("success") is True
    assert body["user"]["email"] == unique_user_data["email"]
    assert body["accessToken"].startswith("Bearer ")
    assert body["refreshToken"]

@allure.feature("Создание пользователя")
@allure.story("Создание пользователя, который уже зарегистрирован")
def test_register_existing_user_returns_403(http, unique_user_data, cleanup_user_manual_for_register):
    # Первый вызов
    first_attempt = http.post(REGISTER, json=unique_user_data, timeout=30)
    # передаю токен для удаления юзера фикстурой после теста
    cleanup_user_manual_for_register["token"] = first_attempt.json().get("accessToken")
    # Повтор
    response = http.post(REGISTER, json=unique_user_data, timeout=30)

    allure.attach(str(response.status_code), "HTTP status", allure.attachment_type.TEXT)
    allure.attach(response.text, "Response JSON", allure.attachment_type.JSON)

    body = response.json()
    assert response.status_code == 403
    assert body.get("success") is False
    assert body.get("message") == "User already exists"

@allure.feature("Создание пользователя")
@allure.story("Создание пользователя без одного из обязательных полей")
@pytest.mark.parametrize("missing_field", ["name"])
def test_register_missing_required_field_returns_403(http, unique_user_data, missing_field):
    payload = dict(unique_user_data)
    payload.pop(missing_field)

    response = http.post(REGISTER, json=payload, timeout=30)

    allure.attach(str(response.status_code), "HTTP status", allure.attachment_type.TEXT)
    allure.attach(response.text, "Response JSON", allure.attachment_type.JSON)

    body = response.json()
    assert response.status_code == 403
    assert body.get("success") is False
    assert body.get("message") == "Email, password and name are required fields"
