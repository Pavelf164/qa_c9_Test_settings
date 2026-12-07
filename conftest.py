import pytest 
import uuid
@pytest.fixture
def api_client():
    class APIClient:
        def login(self, payload):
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

            # Успешный вход
            if username == "valid_user" and password == "valid_pass":
                return MockResponse(200, {"token": "valid_token", "id": 123})

            # Несуществующий пользователь или неверные данные
            if username == "invalid_user" or password == "wrong_pass":
                return MockResponse(401, {"message": "Invalid credentials"})

            # Нет логина
            if username is None:
                return MockResponse(400, {"message": "Login is required"})

            # Нет пароля
            if password is None:
                return MockResponse(400, {"message": "Password is required"})

            return MockResponse(400, {"message": "Unknown error"})

    return APIClient()