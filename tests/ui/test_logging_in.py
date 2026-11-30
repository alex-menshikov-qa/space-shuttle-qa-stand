import allure
import pytest
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait
from add.config import Config
from add.locators import ButtonsLocators, SigningLocators


pytestmark = pytest.mark.ui


def click_when_ready(driver, locator):
    """Waits until the element can be clicked, then clicks it."""
    WebDriverWait(driver, 3).until(expected_conditions.element_to_be_clickable(locator)).click()


def log_in(driver, email, password):
    """Fills in the login form and waits for the shipyard's order button."""
    WebDriverWait(driver, 3).until(
        expected_conditions.visibility_of_element_located(ButtonsLocators.ENTER_BUTTON))
    driver.find_element(*SigningLocators.EMAIL_FIELD).send_keys(email)
    driver.find_element(*SigningLocators.PASSWORD_FIELD).send_keys(password)
    driver.find_element(*ButtonsLocators.ENTER_BUTTON).click()
    return WebDriverWait(driver, 3).until(
        expected_conditions.visibility_of_element_located(ButtonsLocators.ORDER_SHUTTLE_BUTTON))


class TestLoggingIn:
    @allure.title("Sign in from the shipyard's sign-in button")
    def test_enter_account_button(self, driver, credentials):
        email, password = credentials
        driver.get(Config.SHIPYARD_URL)
        click_when_ready(driver, ButtonsLocators.ENTER_ACCOUNT_BUTTON)

        make_order_button = log_in(driver, email, password)

        assert make_order_button.is_displayed()

    @allure.title("Sign in from the Account link in the header")
    def test_personal_account_button(self, driver, credentials):
        email, password = credentials
        driver.get(Config.SHIPYARD_URL)
        click_when_ready(driver, ButtonsLocators.PERSONAL_ACCOUNT_BUTTON)

        make_order_button = log_in(driver, email, password)

        assert make_order_button.is_displayed()

    @allure.title("Sign in from the link on the registration form")
    def test_registration_form_button(self, driver, credentials):
        email, password = credentials
        driver.get(Config.SHIPYARD_URL)
        click_when_ready(driver, ButtonsLocators.ENTER_ACCOUNT_BUTTON)
        click_when_ready(driver, ButtonsLocators.REGISTER_INSTEAD_LINK)
        click_when_ready(driver, ButtonsLocators.REGISTRATION_FORM_BUTTON)

        make_order_button = log_in(driver, email, password)

        assert make_order_button.is_displayed()

    @allure.title("Sign in from the link on the password recovery form")
    def test_password_restore_form_button(self, driver, credentials):
        email, password = credentials
        driver.get(Config.SHIPYARD_URL)
        click_when_ready(driver, ButtonsLocators.PERSONAL_ACCOUNT_BUTTON)
        click_when_ready(driver, ButtonsLocators.PASSWORD_RESTORE_BUTTON)
        click_when_ready(driver, ButtonsLocators.FROM_PASSWORD_RESTORE_BUTTON)

        make_order_button = log_in(driver, email, password)

        assert make_order_button.is_displayed()
