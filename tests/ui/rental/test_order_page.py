import allure
import pytest
from data import OrderFormData


pytestmark = pytest.mark.ui

class TestOrderPage:

    @allure.title('Verify Successful Order Creation')
    @allure.description('Verifying successful order creation with two different data sets and two entry points')
    @pytest.mark.parametrize(
        'entrance,name,surname,address,station,phone,date,period',
        (
                [
                    OrderFormData.ORDER_BUTTONS[0], OrderFormData.FIRST_NAME[0],
                    OrderFormData.LAST_NAME[0], OrderFormData.ADDRESS[0], OrderFormData.STATION[0], OrderFormData.PHONE[0],
                    OrderFormData.RENTAL_DATE[0], OrderFormData.RENTAL_PERIOD[0]
                ],
                [
                    OrderFormData.ORDER_BUTTONS[1], OrderFormData.FIRST_NAME[1],
                    OrderFormData.LAST_NAME[1], OrderFormData.ADDRESS[1], OrderFormData.STATION[1], OrderFormData.PHONE[1],
                    OrderFormData.RENTAL_DATE[1], OrderFormData.RENTAL_PERIOD[1]
                ]
        )
    )
    def test_order(self, driver, order_page, created_orders, entrance, name, surname, address, station, phone, date, period):
        order_page.open_order_page(entrance)
        order_page.load_for_whom_page()
        order_page.enter_first_name(name)
        order_page.enter_last_name(surname)
        order_page.enter_address(address)
        order_page.enter_station(station)
        order_page.enter_phone(phone)
        order_page.proceed_order()
        order_page.load_about_rent_page()
        order_page.enter_date(date)
        order_page.choose_period(period)
        order_page.complete_order()
        order_page.load_checking_window()
        order_page.submit_order()

        confirmation_window = order_page.get_confirmation_window()
        created_orders.append(confirmation_window.get_attribute("data-track"))
        assert confirmation_window.is_displayed(), "Confirmation window didn't appear!"

