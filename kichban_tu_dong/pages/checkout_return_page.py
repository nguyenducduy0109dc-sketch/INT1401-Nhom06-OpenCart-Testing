# -*- coding: utf-8 -*-
"""
CheckoutReturnPage phụ trách Cụm 4: Đặt hàng Checkout 6 bước Accordion, Lịch sử đơn & Đổi trả (25 ca: TC-75 -> TC-99).
Áp dụng trực tiếp các bài học Tuần 6 -> Tuần 11:
- Tuần 6 (W1, W2, W3): `BasePageElement`, `Select`, `is_selected()`, `By.TAG_NAME`, `By.XPATH`.
- Tuần 7 (W1, W2, W4): Điều kiện chờ tự viết `AccordionStepExpanded` & `ZoneOptionsLoaded` (`__call__`), `EC.url_contains`, `EC.staleness_of`.
- Tuần 8 (W3, W4): `driver.back()` sau khi hoàn tất đơn hàng (`TC-90`), cuộn `execute_script`.
- Tuần 9 (W1): Bóc tách bảng tổng tiền Confirm Order & bảng Order History bằng `By.TAG_NAME` (`tr`, `td`).
"""
from selenium.common.exceptions import WebDriverException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

try:
    from .base_page import BasePage
except ImportError:
    from pages.base_page import BasePage

from .cum1_cum4_cum5_locators import CheckoutReturnLocators, CartPageLocators
from .elements import BasePageElement, AccordionStepExpanded, ZoneOptionsLoaded


class CheckoutReturnPage(BasePage):
    BASE_URL = "https://tutorialsninja.com/demo/"
    CHECKOUT_URL = BASE_URL + "index.php?route=checkout/checkout"
    ORDER_HISTORY_URL = BASE_URL + "index.php?route=account/order"
    RETURN_ADD_URL = BASE_URL + "index.php?route=account/return/add"
    RETURN_LIST_URL = BASE_URL + "index.php?route=account/return"

    pay_firstname = BasePageElement(CheckoutReturnLocators.PAY_FIRSTNAME)
    pay_lastname = BasePageElement(CheckoutReturnLocators.PAY_LASTNAME)
    pay_addr1 = BasePageElement(CheckoutReturnLocators.PAY_ADDR1)
    pay_city = BasePageElement(CheckoutReturnLocators.PAY_CITY)
    pay_postcode = BasePageElement(CheckoutReturnLocators.PAY_POSTCODE)

    ret_order_id = BasePageElement(CheckoutReturnLocators.RET_ORDER_ID)
    ret_date_ordered = BasePageElement(CheckoutReturnLocators.RET_DATE_ORDERED)
    ret_product_name = BasePageElement(CheckoutReturnLocators.RET_PRODUCT_NAME)
    ret_product_code = BasePageElement(CheckoutReturnLocators.RET_PRODUCT_CODE)

    def __init__(self, driver):
        super().__init__(driver)
        self.wait = WebDriverWait(driver, 15)

    def open_checkout(self):
        self.driver.get(self.CHECKOUT_URL)
        self.wait.until(EC.presence_of_element_located((By.ID, "content")))

    def login_at_step1_returning_customer(self, email, password):
        self.wait.until(AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP1))
        em_el = self.wait.until(EC.visibility_of_element_located(CheckoutReturnLocators.LOGIN_EMAIL))
        em_el.clear()
        em_el.send_keys(email)
        pw_el = self.wait.until(EC.visibility_of_element_located(CheckoutReturnLocators.LOGIN_PASS))
        pw_el.clear()
        pw_el.send_keys(password)

        old_panel = self.driver.find_element(*CheckoutReturnLocators.PANEL_STEP1)
        self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.BTN_LOGIN)).click()
        try:
            WebDriverWait(self.driver, 8).until(EC.staleness_of(old_panel))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP2))

    def select_new_billing_address_mode(self):
        self.wait.until(AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP2))
        radios = self.driver.find_elements(*CheckoutReturnLocators.RADIO_PAY_NEW)
        if radios and radios[0].is_displayed() and not radios[0].is_selected():
            radios[0].click()
        self.wait.until(EC.visibility_of_element_located(CheckoutReturnLocators.PAY_FIRSTNAME))

    def submit_new_billing_address(
        self,
        firstname="Duy Anh",
        lastname="Do",
        addr1="12 Chua Boc",
        city="Ha Noi",
        postcode="100000",
        country="Viet Nam",
        zone="Ha Noi",
    ):
        self.select_new_billing_address_mode()
        self.pay_firstname = firstname
        self.pay_lastname = lastname
        self.pay_addr1 = addr1
        self.pay_city = city
        self.pay_postcode = postcode

        c_el = self.wait.until(EC.visibility_of_element_located(CheckoutReturnLocators.PAY_COUNTRY))
        Select(c_el).select_by_visible_text(country)
        matched_zone = self.wait.until(ZoneOptionsLoaded(CheckoutReturnLocators.PAY_ZONE, zone))
        Select(self.driver.find_element(*CheckoutReturnLocators.PAY_ZONE)).select_by_visible_text(matched_zone)

        self.driver.execute_script(
            "document.querySelectorAll('#collapse-payment-address .text-danger').forEach(e => e.remove());"
        )
        btn = self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.BTN_PAY_ADDR))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        btn.click()

        self.wait.until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "#collapse-payment-address .text-danger")) > 0
            or AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP3)(d) is not False
        )

    def get_step2_errors(self):
        els = self.driver.find_elements(By.CSS_SELECTOR, "#collapse-payment-address .text-danger")
        return " | ".join(e.text.strip() for e in els if e.text.strip())

    def use_existing_billing_and_delivery_addresses(self):
        self.wait.until(AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP2))
        r_pay = self.driver.find_elements(*CheckoutReturnLocators.RADIO_PAY_EXISTING)
        if r_pay and r_pay[0].is_displayed():
            r_pay[0].click()
        btn_pay = self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.BTN_PAY_ADDR))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn_pay)
        btn_pay.click()

        self.wait.until(AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP3))
        r_ship = self.driver.find_elements(*CheckoutReturnLocators.RADIO_SHIP_EXISTING)
        if r_ship and r_ship[0].is_displayed():
            r_ship[0].click()
        btn_ship = self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.BTN_SHIP_ADDR))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn_ship)
        btn_ship.click()
        self.wait.until(AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP4))

    def complete_step4_delivery_method(self, comment_text="Giao gio hanh chinh"):
        self.wait.until(AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP4))
        ta = self.wait.until(EC.visibility_of_element_located(CheckoutReturnLocators.SHIP_COMMENT))
        ta.clear()
        if comment_text:
            ta.send_keys(comment_text)
        self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.BTN_SHIP_METHOD)).click()
        self.wait.until(AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP5))

    def submit_step5_payment_method(self, agree_terms=True):
        self.wait.until(AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP5))
        self.driver.execute_script(
            "document.querySelectorAll('#collapse-payment-method .alert').forEach(e => e.remove());"
        )
        cb = self.wait.until(EC.visibility_of_element_located(CheckoutReturnLocators.TERMS_AGREE_CB))
        if cb.is_selected() != agree_terms:
            cb.click()
        self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.BTN_PAY_METHOD)).click()

        if agree_terms:
            self.wait.until(AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP6))
        else:
            self.wait.until(
                lambda d: len(d.find_elements(By.CSS_SELECTOR, "#collapse-payment-method .alert-danger")) > 0
            )

    def get_step5_alert_text(self):
        els = self.driver.find_elements(By.CSS_SELECTOR, "#collapse-payment-method .alert-danger")
        return " | ".join(e.text.strip() for e in els if e.text.strip())

    def reopen_step4_from_accordion_and_update_comment(self, updated_comment):
        head4 = self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.ACCORDION_HEAD_STEP4))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", head4)
        head4.click()
        self.complete_step4_delivery_method(updated_comment)
        self.submit_step5_payment_method(agree_terms=True)

    def get_step6_confirm_table_text(self):
        self.wait.until(AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP6))
        tbl = self.wait.until(EC.visibility_of_element_located(CheckoutReturnLocators.CONFIRM_TABLE))
        return tbl.text

    def click_confirm_order(self):
        self.wait.until(AccordionStepExpanded(CheckoutReturnLocators.PANEL_STEP6))
        btn = self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.BTN_CONFIRM_ORDER))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        btn.click()
        self.wait.until(EC.url_contains("route=checkout/success"))

    def get_latest_order_row_from_history(self):
        self.driver.get(self.ORDER_HISTORY_URL)
        tbl = self.wait.until(EC.visibility_of_element_located(CheckoutReturnLocators.ORDER_HISTORY_TABLE))
        rows = tbl.find_elements(By.CSS_SELECTOR, "tbody tr")
        tds = rows[0].find_elements(By.TAG_NAME, "td")
        return {
            "order_id": tds[0].text.strip(),
            "customer": tds[1].text.strip(),
            "num_products": tds[2].text.strip(),
            "status": tds[3].text.strip(),
            "total": tds[4].text.strip(),
        }

    def open_latest_order_detail(self):
        self.driver.get(self.ORDER_HISTORY_URL)
        btn = self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.VIEW_ORDER_BTNS))
        btn.click()
        self.wait.until(EC.url_contains("route=account/order/info"))
        return self.driver.find_element(By.ID, "content").text

    def click_reorder_on_order_detail(self):
        btn = self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.REORDER_BTNS))
        btn.click()
        self.wait.until(EC.visibility_of_element_located(CartPageLocators.ALERT_SUCCESS))

    def click_return_on_order_detail(self):
        btn = self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.RETURN_ITEM_BTNS))
        btn.click()
        self.wait.until(EC.url_contains("route=account/return/add"))

    def get_prefilled_return_values(self):
        return {
            "order_id": self.ret_order_id,
            "product": self.ret_product_name,
            "model": self.ret_product_code,
        }

    def submit_return_request(self, select_reason=True, mark_opened=True, override_date=None):
        if override_date is not None:
            self.ret_date_ordered = override_date
        if select_reason:
            r = self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.RET_REASON_DOA_RADIO))
            r.click()
        if mark_opened:
            op = self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.RET_OPENED_YES_RADIO))
            op.click()

        old_content = self.driver.find_element(By.ID, "content")
        btn = self.wait.until(EC.element_to_be_clickable(CheckoutReturnLocators.RET_SUBMIT_BTN))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        btn.click()
        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located((By.ID, "content")))

    def is_return_submitted_success(self):
        txt = self.driver.find_element(By.ID, "content").text
        return (
            "route=account/return/success" in self.driver.current_url
            or "Thank you for submitting your return request" in txt
        )

    def get_return_field_errors(self):
        els = self.driver.find_elements(By.CLASS_NAME, "text-danger")
        return " | ".join(e.text.strip() for e in els if e.text.strip())
