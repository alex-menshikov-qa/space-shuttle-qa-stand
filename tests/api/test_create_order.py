import pytest
import allure
import requests
from api_data import OrderData


pytestmark = pytest.mark.api


@allure.suite("Order Management")
class TestCreateOrder:

    @allure.title("Test creating order with different color options")
    @pytest.mark.parametrize("color, expected_status", [
        (["PINKY_SWEAR"], 201),
        (["GRAY_RAINBOW"], 201),
        (["PINKY_SWEAR", "GRAY_RAINBOW"], 201),
        ([], 201),
    ])
    def test_create_order_with_color(self, config, created_orders, color, expected_status):
        url = f"{config}/api/v1/orders"
        payload = {**OrderData.get_order_data(), "color": color}

        with allure.step(f"Sending POST request with color: {color}"):
            response = requests.post(url, json=payload, timeout=10)

        if response.status_code == 201:
            created_orders.append(response.json()["track"])

        with allure.step(f"Verifying response status code is {expected_status}"):
            assert response.status_code == expected_status, f"Expected status {expected_status}, got {response.status_code}"

        with allure.step("Checking that the order keeps the chosen color"):
            track = response.json()["track"]
            order_response = requests.get(f"{config}/api/v1/orders/track", params={"t": track}, timeout=10)
            assert order_response.status_code == 200, f"Expected status 200, got {order_response.status_code}"
            assert order_response.json()["order"]["color"] == color, "The order should keep the chosen color"

    @allure.title("Test order creation and check 'track' field in response")
    def test_create_order_and_check_track_field(self, config, created_orders):
        url = f"{config}/api/v1/orders"
        payload = {**OrderData.get_order_data(), "color": ["PINKY_SWEAR"]}

        with allure.step("Sending POST request to create order with color: PINKY_SWEAR"):
            response = requests.post(url, json=payload, timeout=10)

        if response.status_code == 201:
            created_orders.append(response.json()["track"])

        assert response.status_code == 201, "Expected status code 201 for order creation"
        response_json = response.json()

        with allure.step("Verifying 'track' field is present in the response"):
            assert "track" in response_json, "Response should contain 'track' field"
            assert isinstance(response_json["track"], int), "'track' should be a number"
