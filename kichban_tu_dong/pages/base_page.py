from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException,
)
from .locators import BaseLocators


class BasePage:
    BASE_URL = "https://tutorialsninja.com/demo/"

    def __init__(self, driver, timeout=15):
        self.driver = driver
        self.wait = WebDriverWait(
            driver,
            timeout,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        )

    def wait_page_ready(self):
        self.wait.until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )

    def open_url(self, path=""):
        self.driver.get(self.BASE_URL + path)
        self.wait_page_ready()

    def find_visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_clickable(self, locator):
        return self.wait.until(EC.element_to_be_clickable(locator))

    def click(self, locator):
        elem = self.find_clickable(locator)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elem)
        elem.click()
        return elem

    def type_text(self, locator, value):
        elem = self.find_clickable(locator)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elem)
        elem.clear()
        if str(value) != "":
            elem.send_keys(str(value))
        return elem

    def ensure_usd_currency(self):
        self.click(BaseLocators.CURRENCY_BTN)
        old_body = self.driver.find_element("tag name", "body")
        self.click(BaseLocators.USD_OPTION)
        self.wait.until(EC.staleness_of(old_body))
        self.wait_page_ready()

    def get_cart_header_text(self):
        return self.wait.until(
            lambda d: d.find_element(*BaseLocators.CART_TOTAL_BTN).text.strip()
        )

    def get_success_alert_text(self, timeout=5):
        try:
            el = WebDriverWait(
                self.driver,
                timeout,
                ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
            ).until(EC.visibility_of_element_located(BaseLocators.ALERT_SUCCESS))
            return el.text.strip()
        except TimeoutException:
            return ""

    def get_danger_alert_text(self, timeout=5):
        try:
            el = WebDriverWait(
                self.driver,
                timeout,
                ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
            ).until(EC.visibility_of_element_located(BaseLocators.ALERT_DANGER))
            return el.text.strip()
        except TimeoutException:
            return ""
