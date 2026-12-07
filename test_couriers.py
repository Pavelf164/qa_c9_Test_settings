import pytest

@pytest.mark.parametrize(
    "payload,expected_status,expected_key_or_message",
    [
        ({"login": "valid_user", "password": "valid_pass"}, 200, "id"),
        ({"password": "valid_pass"}, 400, "Login is required"),
        ({"login": "valid_user"}, 400, "Password is required"),
        ({"login": "invalid_user", "password": "wrong_pass"}, 401, "Invalid credentials"),
    ],
    ids=[
        "success_login",
        "missing_login",
        "missing_password",
        "invalid_credentials",
    ],
)
def test_login_scenarios(api_client, payload, expected_status, expected_key_or_message):
    response = api_client.login(payload)  # Вызов с одним аргументом
    assert response.status_code == expected_status

    data = response.json()

    if expected_status == 200:
        assert "id" in data
    else:
        assert data.get("message") == expected_key_or_message