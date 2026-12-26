import pytest
import allure
import requests
from api_data import defect_enabled, SeededDefect, check_seeded_defect


pytestmark = pytest.mark.api


@allure.suite("Autopilot Creation Tests")
class TestCreateAutopilot:

    @allure.title("Test successful autopilot registration")
    def test_create_autopilot_successfully(self, setup_and_teardown):
        payload, response = setup_and_teardown
        assert response.status_code == 201, "Expected status code 201 for successful registration"
        assert response.json() == {"ok": True}, "Response should be {'ok': True}"

    @allure.title("Test duplicate autopilot registration")
    def test_create_duplicate_autopilot(self, register_new_autopilot, setup_and_teardown):
        payload, response = setup_and_teardown
        duplicate_payload, duplicate_response = register_new_autopilot(payload)
        assert duplicate_response.status_code == 409, "Expected status code 409 for existent login name"
        assert "This login is already in use" in duplicate_response.json()["message"]

    @pytest.mark.xfail(
        defect_enabled("MISSING_NAME_409"),
        reason="Seeded defect BUG_MISSING_NAME_409: a request without firstName returns 409 instead of 400",
        raises=SeededDefect,
        strict=True,
    )
    @allure.title("Test autopilot creation with an empty body")
    def test_create_autopilot_with_empty_body(self, config):
        url = f"{config}/api/v1/autopilot"
        response = requests.post(url, json={}, timeout=10)
        check_seeded_defect("MISSING_NAME_409", response, 409, "This login is already in use")
        assert response.status_code == 400, "Expected status code 400 for an empty body"
        assert response.json()['message'] == "Insufficient data to create an account"

    @allure.title("A deleted autopilot's login can be registered again")
    def test_login_is_free_after_deletion(self, setup_and_teardown, register_new_autopilot,
                                          login_autopilot, delete_autopilot):
        payload, response = setup_and_teardown
        assert response.status_code == 201, "Expected status code 201 for successful registration"

        login_response = login_autopilot({"login": payload["login"], "password": payload["password"]})
        assert login_response.status_code == 200, "Expected status code 200 for successful login"
        delete_response = delete_autopilot({"id": login_response.json()["id"]})
        assert delete_response.status_code == 200, "Expected status code 200 for deletion"

        repeat_payload, repeat_response = register_new_autopilot(payload)
        assert repeat_response.status_code == 201, "The login should be free after deletion"

    @allure.title("Test autopilot creation without login")
    def test_create_autopilot_without_login(self, generate_user_data, config):
        url = f"{config}/api/v1/autopilot"
        payload = {
            "password": generate_user_data['password'],
            "firstName": generate_user_data['first_name']
        }

        response = requests.post(url, json=payload, timeout=10)
        assert response.status_code == 400, "Expected status code 400 for missing login"
        assert response.json()['message'] == "Insufficient data to create an account"

    @allure.title("Test autopilot creation without password")
    def test_create_autopilot_without_password(self, generate_user_data, config):
        url = f"{config}/api/v1/autopilot"
        payload = {
            "login": generate_user_data['login'],
            "firstName": generate_user_data['first_name']
        }

        response = requests.post(url, json=payload, timeout=10)
        assert response.status_code == 400, "Expected status code 400 for missing password"
        assert response.json()['message'] == "Insufficient data to create an account"

    @pytest.mark.xfail(
        defect_enabled("MISSING_NAME_409"),
        reason="Seeded defect BUG_MISSING_NAME_409: registration without firstName returns 409 instead of 400",
        raises=SeededDefect,
        strict=True,
    )
    @allure.title("Test autopilot creation without first name")
    def test_create_autopilot_without_first_name(self, generate_user_data, config):
        url = f"{config}/api/v1/autopilot"
        payload = {
            "login": generate_user_data['login'],
            "password": generate_user_data['password'],
        }

        response = requests.post(url, json=payload, timeout=10)
        check_seeded_defect("MISSING_NAME_409", response, 409, "This login is already in use")
        assert response.status_code == 400, "Expected status code 400 for missing first name"
        assert response.json()['message'] == "Insufficient data to create an account"

    @allure.title("Deleting an autopilot that does not exist answers 404")
    def test_delete_nonexistent_autopilot(self, config):
        response = requests.delete(f"{config}/api/v1/autopilot/0", timeout=10)
        assert response.status_code == 404, "Expected status code 404 for a nonexistent autopilot"
        assert response.json()["message"] == "There is no autopilot with such id"
