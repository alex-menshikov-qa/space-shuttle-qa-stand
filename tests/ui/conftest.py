import os

import allure
import pytest
import requests
from selenium import webdriver
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait

from add.config import Config
from add.locators import ButtonsLocators


@pytest.fixture(scope="session", autouse=True)
def stand_is_up():
    try:
        requests.get(f"{Config.URL}/health", timeout=5).raise_for_status()
    except requests.RequestException:
        pytest.skip(f"Stand is not available: {Config.URL}")


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    if os.getenv("CI"):
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    chrome = webdriver.Chrome(options=options)
    chrome.get(Config.URL)
    yield chrome
    chrome.quit()


@pytest.fixture
def register_page(driver):
    driver.get(Config.SHIPYARD_URL)
    driver.find_element(*ButtonsLocators.ENTER_ACCOUNT_BUTTON).click()
    WebDriverWait(driver, 15).until(
        expected_conditions.visibility_of_element_located(ButtonsLocators.ENTER_BUTTON))

    driver.find_element(*ButtonsLocators.REGISTER_INSTEAD_LINK).click()
    WebDriverWait(driver, 15).until(
        expected_conditions.visibility_of_element_located(ButtonsLocators.REGISTER_BUTTON))


@pytest.fixture
def credentials():
    if not (Config.TEST_EMAIL and Config.TEST_PASSWORD):
        pytest.skip("Set TEST_EMAIL and TEST_PASSWORD to run login-dependent tests")
    return Config.TEST_EMAIL, Config.TEST_PASSWORD


@pytest.fixture
def created_users():
    users = []

    yield users

    for email, password in users:
        login = requests.post(f"{Config.URL}/api/v1/auth/login",
                              json={"email": email, "password": password}, timeout=10)
        if login.status_code == 200:
            token = login.json()["access_token"]
            requests.delete(f"{Config.URL}/api/v1/auth/me",
                            headers={"Authorization": f"Bearer {token}"}, timeout=10)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attaches a screenshot to the Allure report when a UI test fails."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        driver = item.funcargs.get("driver")
        if driver is not None:
            try:
                allure.attach(
                    driver.get_screenshot_as_png(),
                    name="Screenshot on failure",
                    attachment_type=allure.attachment_type.PNG,
                )
            except Exception:
                pass  # the browser may be gone already; the test has failed anyway


@pytest.fixture
def created_orders():
    tracks = []

    yield tracks

    for track in tracks:
        requests.put(f"{Links.URL}/api/v1/orders/cancel", json={"track": track}, timeout=10)

