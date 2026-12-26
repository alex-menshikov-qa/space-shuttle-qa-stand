import pytest
import allure
from api_data import defect_enabled, SeededDefect, check_seeded_defect


pytestmark = pytest.mark.api


@allure.suite("Autopilot Login Tests")
class TestAutopilotLogin:

    @allure.title("Login with the password sent as a number fails")
    def test_login_with_numeric_password(self, setup_and_teardown, login_autopilot):
        payload, response = setup_and_teardown
        login_payload = {
            "login": payload['login'],
            "password": int(payload['password'])
        }

        login_response = login_autopilot(login_payload)
        assert login_response.status_code == 400, "Expected status code 400 for a non-string password"
        assert login_response.json()['message'] == "Insufficient data to log in"

    @allure.title("Test login without login")
    def test_login_without_login(self, generate_user_data, login_autopilot):
        payload = {
            "password": generate_user_data['password']
        }
        response = login_autopilot(payload)
        assert response.status_code == 400, "Expected status code 400 for missing login"
        assert response.json()['message'] == "Insufficient data to log in"

    @pytest.mark.xfail(
        defect_enabled("LOGIN_NO_PASSWORD_504"),
        reason="Seeded defect BUG_LOGIN_NO_PASSWORD_504: login without password returns 504 instead of 400",
        raises=SeededDefect,
        strict=True,
    )
    @allure.title("Test login without password")
    def test_login_without_password(self, generate_user_data, login_autopilot):
        payload = {
            "login": generate_user_data['login']
        }
        response = login_autopilot(payload)
        check_seeded_defect("LOGIN_NO_PASSWORD_504", response, 504, "Service unavailable")
        assert response.status_code == 400, "Expected status code 400 for missing password"
        assert response.json()['message'] == "Insufficient data to log in"

    @allure.title("Test login with a wrong password")
    def test_login_with_wrong_password(self, setup_and_teardown, login_autopilot):
        payload, response = setup_and_teardown
        wrong_password = "0000" if payload['password'] != "0000" else "1111"
        login_response = login_autopilot({"login": payload['login'], "password": wrong_password})
        assert login_response.status_code == 404, "Expected status code 404 for a wrong password"
        assert login_response.json()['message'] == "Account not found"

    @allure.title("Test login without both fields")
    def test_login_without_both_fields(self, login_autopilot):
        response = login_autopilot({})
        assert response.status_code == 400, "Expected status code 400 for an empty body"
        assert response.json()['message'] == "Insufficient data to log in"

    @allure.title("Test login for nonexistent user")
    def test_login_for_nonexistent_user(self, login_autopilot):
        payload = {
            "login": "nonexistentUser",
            "password": "anyPassword"
        }
        response = login_autopilot(payload)
        assert response.status_code == 404, "Expected status code 404 for nonexistent user"
        assert response.json()['message'] == "Account not found"

    @allure.title("Test successful login returns id")
    def test_successful_login_returns_id(self, setup_and_teardown, login_autopilot):
        payload, response = setup_and_teardown
        login_payload = {
            "login": payload['login'],
            "password": payload['password']
        }

        login_response = login_autopilot(login_payload)
        assert login_response.status_code == 200, "Expected status code 200 for successful login"
        assert 'id' in login_response.json(), "Response should contain autopilot ID"
        assert isinstance(login_response.json()['id'], int), "'id' should be a number"
