import pytest
import allure
import requests


pytestmark = pytest.mark.api


@allure.suite("Order Management")
class TestGetOrderList:

    @allure.title("Get list of orders successfully")
    def test_get_orders_response_list(self, config):
        url = f"{config}/api/v1/orders"
        response = requests.get(url, timeout=10)
        assert response.status_code == 200, "Expected status code 200 for the order list"
        response_json = response.json()

        with allure.step("Check that 'orders' key is present in the response"):
            assert 'orders' in response_json, "'orders' key should be present in the response"

        with allure.step("Validate that 'orders' contains a list"):
            assert isinstance(response_json['orders'], list), "Response should contain a list of orders"
