from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException, NoSuchElementException
from .base_page import BasePage
from .locators import CartLocators, BaseLocators


class CartPage(BasePage):
    def open_cart(self):
        self.open_url("index.php?route=checkout/cart")
        self.find_visible(CartLocators.EMPTY_CONTENT)

    def clear_all_items(self):
        self.open_cart()
        for _ in range(10):
            self.wait_page_ready()
            btns = [
                b
                for b in self.driver.find_elements(*CartLocators.REMOVE_BTN_IN_ROW)
                if b.is_displayed()
            ]
            if not btns:
                break
            old_content = self.driver.find_element(*CartLocators.EMPTY_CONTENT)
            btns[0].click()
            WebDriverWait(self.driver, 10).until(EC.staleness_of(old_content))
            self.wait_page_ready()
            self.find_visible(CartLocators.EMPTY_CONTENT)

    def get_rows_count(self):
        return len(self.driver.find_elements(*CartLocators.CART_ROWS))

    def update_first_item_qty(self, new_qty):
        qty_input = self.find_clickable(CartLocators.QTY_INPUT_IN_ROW)
        qty_input.clear()
        qty_input.send_keys(str(new_qty))
        old_content = self.driver.find_element(*CartLocators.EMPTY_CONTENT)
        update_btn = self.find_clickable(CartLocators.UPDATE_BTN_IN_ROW)
        update_btn.click()
        WebDriverWait(self.driver, 10).until(EC.staleness_of(old_content))
        self.wait_page_ready()
        self.find_visible(CartLocators.EMPTY_CONTENT)

    def get_page_text(self):
        return self.wait.until(
            lambda d: d.find_element(*CartLocators.EMPTY_CONTENT).text
        )

    def apply_coupon(self, code):
        # Chi bam mo accordion neu o input chua hien thi
        inputs = [
            el for el in self.driver.find_elements(*CartLocators.COUPON_INPUT) if el.is_displayed()
        ]
        if not inputs:
            self.click(CartLocators.COUPON_ACCORDION)
        coupon_input = self.find_clickable(CartLocators.COUPON_INPUT)
        coupon_input.clear()
        if code:
            coupon_input.send_keys(code)
        self.click(CartLocators.APPLY_COUPON_BTN)
        self.wait.until(EC.visibility_of_element_located(BaseLocators.ALERT_DANGER))

    def estimate_and_apply_shipping(self, country_name="Viet Nam", zone_name="Ha Noi", postcode="100000"):
        countries = [
            el for el in self.driver.find_elements(*CartLocators.COUNTRY_SELECT) if el.is_displayed()
        ]
        if not countries:
            self.click(CartLocators.SHIPPING_ACCORDION)

        country_el = self.find_clickable(CartLocators.COUNTRY_SELECT)
        Select(country_el).select_by_visible_text(country_name)

        # Doi AJAX tai xong danh sach Tinh/Thanh pho cua Viet Nam (chua chữ Ha Noi hoac > 2 options)
        def zone_loaded(d):
            z = d.find_element(*CartLocators.ZONE_SELECT)
            txt = z.text
            return zone_name in txt or len(z.find_elements("tag name", "option")) > 2

        WebDriverWait(
            self.driver,
            12,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        ).until(zone_loaded)

        zone_el = self.find_clickable(CartLocators.ZONE_SELECT)
        try:
            Select(zone_el).select_by_visible_text(zone_name)
        except Exception:
            Select(zone_el).select_by_index(1)

        self.type_text(CartLocators.POSTCODE_INPUT, postcode)
        self.click(CartLocators.GET_QUOTES_BTN)

        radio = self.find_clickable(CartLocators.SHIPPING_RADIO)
        if not radio.is_selected():
            radio.click()

        # Khi bam Apply Shipping, OpenCart redirect/tai lai trang checkout/cart -> doi DOM cu stale truoc!
        old_content = self.driver.find_element(*CartLocators.EMPTY_CONTENT)
        self.click(CartLocators.APPLY_SHIPPING_BTN)
        WebDriverWait(self.driver, 12).until(EC.staleness_of(old_content))
        self.wait_page_ready()
        self.wait.until(EC.visibility_of_element_located(BaseLocators.ALERT_SUCCESS))
