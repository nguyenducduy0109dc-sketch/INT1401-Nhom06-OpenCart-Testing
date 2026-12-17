# -*- coding: utf-8 -*-
"""
CartPage nâng cấp toàn diện theo chuẩn giáo trình Tuần 6 -> Tuần 11:
- Tuần 6 (W1, W2): `Keys.ENTER` cập nhật số lượng, `Select` (`select_by_visible_text`, `select_by_index`, `first_selected_option`), `is_selected()`.
- Tuần 7 (W1, W2, W4): Custom Wait `ZoneOptionsLoaded` (`__call__`), `EC.staleness_of`.
- Tuần 8 (W3) & Tuần 9 (W1): Duyệt bảng giỏ hàng `<table>` bằng `By.TAG_NAME` (`tr`, `td`), chụp ảnh bảng `element.screenshot()`.
"""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

try:
    from .base_page import BasePage
except ImportError:
    from pages.base_page import BasePage

from .cum1_cum4_cum5_locators import CartPageLocators
from .elements import BasePageElement, ZoneOptionsLoaded


class CartPage(BasePage):
    BASE_URL = "https://tutorialsninja.com/demo/"
    CART_URL = BASE_URL + "index.php?route=checkout/cart"

    coupon_box = BasePageElement(CartPageLocators.COUPON_INPUT)
    postcode_box = BasePageElement(CartPageLocators.POSTCODE_INPUT)

    def __init__(self, driver):
        super().__init__(driver)
        self.wait = WebDriverWait(driver, 12)

    def open_cart(self):
        self.driver.get(self.CART_URL)
        self.wait.until(EC.presence_of_element_located(CartPageLocators.CONTENT_DIV))

    def clear_cart_completely(self):
        self.open_cart()
        for _ in range(8):
            rm_btns = [b for b in self.driver.find_elements(*CartPageLocators.REMOVE_BTNS) if b.is_displayed()]
            if not rm_btns:
                break
            old_content = self.driver.find_element(*CartPageLocators.CONTENT_DIV)
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", rm_btns[0])
            rm_btns[0].click()
            try:
                WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
            except (TimeoutException, WebDriverException):
                pass
            self.wait.until(EC.presence_of_element_located(CartPageLocators.CONTENT_DIV))

    def get_cart_table_rows_data(self):
        tables = self.driver.find_elements(*CartPageLocators.CART_FORM_TABLE)
        if not tables:
            return []
        tbody_rows = tables[0].find_elements(By.CSS_SELECTOR, "tbody tr")
        parsed = []
        for row in tbody_rows:
            tds = row.find_elements(By.TAG_NAME, "td")
            if len(tds) >= 6:
                qty_inps = tds[3].find_elements(By.TAG_NAME, "input")
                qty_val = qty_inps[0].get_attribute("value") if qty_inps else ""
                parsed.append({
                    "name": tds[1].text.strip(),
                    "model": tds[2].text.strip(),
                    "qty": qty_val,
                    "unit_price": tds[4].text.strip(),
                    "total": tds[5].text.strip(),
                })
        return parsed

    def update_first_item_quantity(self, new_qty, submit_with_enter=False):
        old_content = self.driver.find_element(*CartPageLocators.CONTENT_DIV)
        inp = self.wait.until(EC.visibility_of_element_located(CartPageLocators.QTY_INPUTS))
        inp.clear()
        inp.send_keys(str(new_qty))

        if submit_with_enter:
            inp.send_keys(Keys.ENTER)
        else:
            btn = self.wait.until(EC.element_to_be_clickable(CartPageLocators.UPDATE_BTNS))
            btn.click()

        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located(CartPageLocators.CONTENT_DIV))

    def apply_coupon(self, code_str):
        toggle = self.wait.until(EC.element_to_be_clickable(CartPageLocators.COUPON_TOGGLE))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", toggle)
        toggle.click()
        inp = self.wait.until(EC.visibility_of_element_located(CartPageLocators.COUPON_INPUT))
        inp.clear()
        if code_str:
            inp.send_keys(code_str)

        self.driver.execute_script("document.querySelectorAll('div.alert').forEach(e => e.remove());")
        self.wait.until(EC.element_to_be_clickable(CartPageLocators.APPLY_COUPON_BTN)).click()
        self.wait.until(
            lambda d: len(d.find_elements(*CartPageLocators.ALERT_DANGER)) > 0
            or len(d.find_elements(*CartPageLocators.ALERT_SUCCESS)) > 0
        )

    def estimate_and_apply_shipping(self, country_text="Viet Nam", zone_text="Ha Noi", postcode="100000"):
        toggle = self.wait.until(EC.element_to_be_clickable(CartPageLocators.SHIPPING_TOGGLE))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", toggle)
        toggle.click()

        country_el = self.wait.until(EC.visibility_of_element_located(CartPageLocators.COUNTRY_SELECT))
        c_sel = Select(country_el)
        c_sel.select_by_visible_text(country_text)
        assert country_text in c_sel.first_selected_option.text

        if zone_text:
            matched_zone = self.wait.until(ZoneOptionsLoaded(CartPageLocators.ZONE_SELECT, zone_text))
            Select(self.driver.find_element(*CartPageLocators.ZONE_SELECT)).select_by_visible_text(matched_zone)
        else:
            self.wait.until(lambda d: len(Select(d.find_element(*CartPageLocators.ZONE_SELECT)).options) > 1)
            Select(self.driver.find_element(*CartPageLocators.ZONE_SELECT)).select_by_index(0)

        self.postcode_box = postcode
        self.driver.execute_script("document.querySelectorAll('div.text-danger').forEach(e => e.remove());")
        self.wait.until(EC.element_to_be_clickable(CartPageLocators.GET_QUOTES_BTN)).click()

        if not zone_text:
            self.wait.until(lambda d: len(d.find_elements(By.CLASS_NAME, "text-danger")) > 0)
            return

        radio = self.wait.until(EC.element_to_be_clickable(CartPageLocators.FLAT_RATE_RADIO))
        if not radio.is_selected():
            radio.click()

        old_content = self.driver.find_element(*CartPageLocators.CONTENT_DIV)
        self.wait.until(EC.element_to_be_clickable(CartPageLocators.APPLY_SHIPPING_BTN)).click()
        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located(CartPageLocators.CONTENT_DIV))

    def capture_totals_screenshot(self, filepath):
        tables = self.driver.find_elements(*CartPageLocators.TOTALS_TABLES)
        if tables:
            target = tables[-1]
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", target)
            if target.is_displayed():
                target.screenshot(filepath)

    def get_content_text(self):
        return self.wait.until(EC.presence_of_element_located(CartPageLocators.CONTENT_DIV)).text

    def get_danger_alert_text(self):
        els = self.driver.find_elements(*CartPageLocators.ALERT_DANGER)
        return " | ".join(e.text.strip() for e in els if e.text.strip())

    def get_success_alert_text(self):
        els = self.driver.find_elements(*CartPageLocators.ALERT_SUCCESS)
        return " | ".join(e.text.strip() for e in els if e.text.strip())

    def get_field_danger_text(self):
        els = self.driver.find_elements(By.CLASS_NAME, "text-danger")
        return " | ".join(e.text.strip() for e in els if e.text.strip())
