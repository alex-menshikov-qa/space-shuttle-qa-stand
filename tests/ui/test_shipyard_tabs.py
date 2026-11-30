import allure
import pytest
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait
from add.config import Config
from add.locators import ShipyardPageLocators


pytestmark = pytest.mark.ui


def section_is_at_top(driver, section_locator):
    """True when the section's top is at the top of the scrolling catalog."""
    catalog = driver.find_element(*ShipyardPageLocators.CATALOG)
    section = driver.find_element(*section_locator)
    offset = driver.execute_script(
        "return arguments[1].getBoundingClientRect().top - arguments[0].getBoundingClientRect().top;",
        catalog, section)
    return abs(offset) <= 8


class TestShipyardTabs:
    @allure.title("Hulls tab is active and the catalog starts at Hulls")
    def test_hulls_tab_active_by_default(self, driver):
        driver.get(Config.SHIPYARD_URL)
        hulls_tab_selected = WebDriverWait(driver, 3).until(
            expected_conditions.visibility_of_element_located(ShipyardPageLocators.HULLS_SELECTED))

        assert hulls_tab_selected.is_displayed()
        assert section_is_at_top(driver, ShipyardPageLocators.HULLS_BLOCK), "The catalog should start at the Hulls section"

    @allure.title("Engines tab scrolls the catalog to the Engines section")
    def test_engines_tab_chosen(self, driver):
        driver.get(Config.SHIPYARD_URL)
        driver.find_element(*ShipyardPageLocators.ENGINES_TAB).click()
        WebDriverWait(driver, 3).until(
            lambda d: section_is_at_top(d, ShipyardPageLocators.ENGINES_BLOCK),
            message="The catalog did not scroll to the Engines section")
        engines_tab_selected = WebDriverWait(driver, 3).until(
            expected_conditions.visibility_of_element_located(ShipyardPageLocators.ENGINES_SELECTED))

        assert engines_tab_selected.is_displayed()

    @allure.title("Modules tab scrolls the catalog to the Modules section")
    def test_modules_tab_chosen(self, driver):
        driver.get(Config.SHIPYARD_URL)
        driver.find_element(*ShipyardPageLocators.MODULES_TAB).click()
        WebDriverWait(driver, 3).until(
            lambda d: section_is_at_top(d, ShipyardPageLocators.MODULES_BLOCK),
            message="The catalog did not scroll to the Modules section")
        modules_tab_selected = WebDriverWait(driver, 3).until(
            expected_conditions.visibility_of_element_located(ShipyardPageLocators.MODULES_SELECTED))

        assert modules_tab_selected.is_displayed()
