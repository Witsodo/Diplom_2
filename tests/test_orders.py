import allure
import pytest

@allure.feature("Создание заказа")
@allure.story("Создание заказа с авторизацией и валидными ингредиентами")
def test_create_order_with_auth_and_ingredients(http, endpoints, auth_headers):
    # Получаем список ингредиентов
    resp_ing = http.get(endpoints["ingredients"], timeout=30)
    ing_ids = [i["_id"] for i in resp_ing.json()["data"][:2]]

    response = http.post(endpoints["orders"], json={"ingredients": ing_ids}, headers=auth_headers, timeout=30)

    allure.attach(str(response.status_code), "HTTP status", allure.attachment_type.TEXT)
    allure.attach(response.text, "Response JSON", allure.attachment_type.JSON)

    body = response.json()
    assert response.status_code in (200, 201)
    assert body.get("success") is True
    assert "order" in body and "number" in body["order"]

@allure.feature("Создание заказа")
@allure.story("Создание заказа без авторизации")
@pytest.mark.xfail(
    reason=("Документация: для создания заказа требуется авторизация (ожидается 401 Unauthorized).\n"
        "Факт: заказ успешно создаётся без токена и возвращает 200 OK с объектом заказа."
        "Тест сохраняю по документации, xfail для фиксации"
    )
)
def test_create_order_without_auth(http, endpoints):
    # Получаем список ингредиентов
    resp_ing = http.get(endpoints["ingredients"], timeout=30)
    ing_ids = [i["_id"] for i in resp_ing.json()["data"][:2]]
    response = http.post(endpoints["orders"], json={"ingredients": ing_ids}, timeout=30)

    allure.attach(str(response.status_code), "HTTP status", allure.attachment_type.TEXT)
    allure.attach(response.text, "Response JSON", allure.attachment_type.JSON)

    # По документации — 401 Unauthorized
    assert response.status_code == 401
    body = response.json()
    assert body.get("success") is False
    assert body.get("message") == "You should be authorised"

@allure.feature("Создание заказа")
@allure.story("Создание заказа без ингредиентов")
def test_create_order_without_ingredients(http, endpoints, auth_headers):
    response = http.post(endpoints["orders"], json={"ingredients": []}, headers=auth_headers, timeout=30)

    allure.attach(str(response.status_code), "HTTP status", allure.attachment_type.TEXT)
    allure.attach(response.text, "Response JSON", allure.attachment_type.JSON)

    assert response.status_code == 400
    body = response.json()
    assert body.get("success") is False
    assert body.get("message") == "Ingredient ids must be provided"

@allure.feature("Создание заказа")
@allure.story("Создание заказа с неверным хешем ингредиента")
@pytest.mark.xfail(
    reason=(
        "Документация: при невалидном хеше ингредиента должен быть 500 Internal Server Error.\n"
        "Факт: сервер возвращает 400 Bad Request и сообщение "
        "'One or more ids provided are incorrect'. Я передаю валидный по форме ObjectId "
        "(24 hex-символа),но заведомо невалидный по содержанию. "
        "Тест сохраняю по документации, xfail для фиксации"
    )
)
def test_create_order_with_invalid_ingredient(http, endpoints, auth_headers):
    invalid_id = "aaaaaaaaaaaaaaaaaaaaaaaa"
    response = http.post(endpoints["orders"], json={"ingredients": [invalid_id]}, headers=auth_headers, timeout=30)

    allure.attach(str(response.status_code), "HTTP status", allure.attachment_type.TEXT)
    allure.attach(response.text, "Response JSON", allure.attachment_type.JSON)

    # по документации ожидаем 500
    assert response.status_code == 500
