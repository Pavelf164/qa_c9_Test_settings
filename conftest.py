import pytest
import uuid

# Константы для удобства (можно менять в одном месте)
VALID_USER = "valid_user"
VALID_PASS = "valid_pass"
COURIER_ID = 123

@pytest.fixture
def api_client():
    class APIClient:
        @staticmethod
        def login(payload):
            class MockResponse:
                def __init__(self, status, data):
                    self.status_code = status
                    self.data = data

                def raise_for_status(self):
                    if self.status_code >= 400:
                        raise Exception("Login failed")

                def json(self):
                    return self.data

            username = payload.get("login")
            password = payload.get("password")

            # 1. Сначала проверяем обязательные поля (порядок важен!)
            if username is None:
                return MockResponse(400, {"message": "Login is required"})
            if password is None:
                return MockResponse(400, {"message": "Password is required"})

            # 2. Потом проверяем успешные сценарии
            if username == VALID_USER and password == VALID_PASS:
                return MockResponse(200, {"token": "valid_token", "id": COURIER_ID})

            # 3. Затем негативные сценарии (неверные данные)
            if username == "invalid_user" or password == "wrong_pass":
                return MockResponse(401, {"message": "Invalid credentials"})

            # 4. Общий случай ошибки
            return MockResponse(400, {"message": "Unknown error"})

        @staticmethod
        def create_courier(courier_data, token):
            class MockResponse:
                def __init__(self, status):
                    self.status_code = status

                def raise_for_status(self):
                    if self.status_code >= 400:
                        raise Exception("Create failed")

                def json(self):
                    return {"id": courier_data.get("id")}
            
            # Имитация создания курьера
            return MockResponse(201)

        @staticmethod
        def delete_courier(courier_id, token):
            class MockResponse:
                def __init__(self, status):
                    self.status_code = status

                def raise_for_status(self):
                    if self.status_code >= 400:
                        raise Exception("Delete failed")

                def json(self):
                    return {}
            
            # Имитация удаления курьера
            return MockResponse(200)

    return APIClient()


@pytest.fixture
def auth_token(api_client):
    # Эта фикстура нужна для совместимости, если тесты требуют токен отдельно
    # Но в наших тестах мы передаем payload прямо в login, поэтому этот метод
    # будет вызываться косвенно или можно оставить как заглушку, если тесты ждут именно такой сигнатуры.
    # Однако, чтобы избежать ошибок, если тесты вызывают api_client.login({"login":..., "password":...}),
    # эта фикстура может быть не нужна напрямую, но пусть будет для структуры.
    
    # Если тесты пытаются вызвать auth_token без передачи payload, этот код может упасть.
    # В нашем случае тесты используют api_client.login(payload), поэтому auth_token 
    # может быть упрощена или удалена, если она не используется напрямую в тестах.
    
    # ВАЖНО: Если твои тесты НЕ используют фикстуру auth_token напрямую, 
    # а работают только через api_client.login(payload), то эту фикстуру можно удалить.
    # Но если она нужна для других тестов - оставь. Ниже безопасная реализация.
    
    resp = api_client.login({"login": VALID_USER, "password": VALID_PASS})
    resp.raise_for_status()
    return resp.json()["token"]


@pytest.fixture
def unique_courier(api_client, auth_token):
    courier_data = {
        "id": str(uuid.uuid4()),
        "name": f"Courier_{uuid.uuid4().hex[:8]}",
        "phone": f"+7{uuid.uuid4().int % 1000000000:010d}"  # Гарантируем 10 цифр после +7
    }
    
    # Создаем курьера через API
    response = api_client.create_courier(courier_data, auth_token)
    response.raise_for_status()

    yield courier_data  # Передаем данные в тест

    # Очистка: удаляем курьера после теста
    try:
        api_client.delete_courier(courier_data["id"], auth_token)
    except Exception:
        pass  # Игнорируем ошибки очистки, чтобы не ломать тест