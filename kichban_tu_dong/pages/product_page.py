from selenium.common.exceptions import WebDriverException
# -*- coding: utf-8 -*-
"""
ProductPage nâng cấp toàn diện theo chuẩn giáo trình Tuần 6 -> Tuần 11:
- Tuần 6 (W1, W2, W3): `BasePageElement` (`clear`, `send_keys`, `get_attribute`), kiểm tra hiển thị phần tử.
- Tuần 7 (W1, W2): `WebDriverWait`, điều kiện chờ tự viết `CartHeaderTextChanged` (`__call__`).
- Tuần 8 (W3): Cuộn trang `execute_script`.
"""
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

try:
    from .base_page import BasePage
except ImportError:
    from pages.base_page import BasePage

from .cum1_cum4_cum5_locators import HomeAndHeaderLocators, ProductPageLocators
from .elements import BasePageElement, CartHeaderTextChanged


class ProductPage(BasePage):
    BASE_URL = "https://tutorialsninja.com/demo/"
    quantity_box = BasePageElement(ProductPageLocators.QTY_INPUT)

    def __init__(self, driver):
        super().__init__(driver)
        self.wait = WebDriverWait(driver, 12)

    def open_home(self):
        self.driver.get(self.BASE_URL)
        self.wait.until(EC.visibility_of_element_located(HomeAndHeaderLocators.LOGO))

    def ensure_usd(self):
        self.open_home()
        try:
            btn = self.wait.until(EC.element_to_be_clickable(HomeAndHeaderLocators.CURRENCY_BTN))
            if "$" not in btn.text:
                btn.click()
                self.wait.until(EC.element_to_be_clickable(HomeAndHeaderLocators.CURRENCY_USD)).click()
                self.wait.until(EC.visibility_of_element_located(HomeAndHeaderLocators.LOGO))
        except Exception:
            pass

    def open_product(self, product_id):
        self.driver.get(f"{self.BASE_URL}index.php?route=product/product&product_id={product_id}")
        self.wait.until(EC.visibility_of_element_located(ProductPageLocators.ADD_TO_CART_BTN))

    def add_to_cart_with_qty(self, qty):
        self.wait.until(
            lambda d: d.execute_script(
                "return document.readyState === 'complete' && typeof jQuery !== 'undefined' && jQuery.active === 0;"
            )
        )
        self.driver.execute_script(
            "document.querySelectorAll('div.alert, div.text-danger').forEach(e => e.remove());"
        )
        el = self.wait.until(EC.visibility_of_element_located(ProductPageLocators.QTY_INPUT))
        el.clear()
        el.send_keys(str(qty))

        btn = self.wait.until(EC.element_to_be_clickable(ProductPageLocators.ADD_TO_CART_BTN))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        btn.click()

        # Chờ đúng 1 lượt AJAX duy nhất hoàn tất (jQuery.active === 0 và thông báo đã có nội dung chữ)
        WebDriverWait(self.driver, 20).until(
            lambda d: d.execute_script("return typeof jQuery !== 'undefined' && jQuery.active === 0;")
            and (
                any(e.text.strip() for e in d.find_elements(*ProductPageLocators.ALERT_SUCCESS))
                or any(e.text.strip() for e in d.find_elements(*ProductPageLocators.FIELD_DANGER))
            )
        )

    def wait_for_header_cart_contains(self, expected_substring):
        return self.wait.until(
            CartHeaderTextChanged(HomeAndHeaderLocators.CART_TOTAL_SPAN, expected_substring)
        )

    def remove_first_item_from_minicart(self):
        cart_btn = self.wait.until(EC.element_to_be_clickable(HomeAndHeaderLocators.CART_BUTTON))
        cart_btn.click()
        rm_btn = self.wait.until(EC.element_to_be_clickable(HomeAndHeaderLocators.MINI_CART_REMOVE_BTNS))
        rm_btn.click()
        return self.wait_for_header_cart_contains("0 item(s)")

    def get_header_cart_text(self):
        return self.wait.until(EC.visibility_of_element_located(HomeAndHeaderLocators.CART_TOTAL_SPAN)).text.strip()

    def get_success_alert_text(self):
        els = self.driver.find_elements(*ProductPageLocators.ALERT_SUCCESS)
        return " | ".join(e.text.strip() for e in els if e.text.strip())

    def get_field_error_texts(self):
        els = self.driver.find_elements(*ProductPageLocators.FIELD_DANGER)
        return " | ".join(e.text.strip() for e in els if e.text.strip())
