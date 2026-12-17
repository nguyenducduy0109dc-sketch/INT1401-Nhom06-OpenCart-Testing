# -*- coding: utf-8 -*-
"""
AffiliateCurrencyPage phụ trách 15 ca tự động Cụm 5 (TC-100 -> TC-113 và TC-124)
theo đúng nội dung bài học Tuần 6 -> Tuần 11:
- Tuần 6 (W1, W2): `BasePageElement` (`get_attribute('value')`), radio/checkbox `is_selected()`.
- Tuần 7 (W1, W2, W4): Điều kiện chờ tự viết `TrackingValuePopulated` (`__call__`), `EC.staleness_of`.
- Tuần 8 (W4): Chuyển đổi tiền tệ lưu trong Cookie/Session & kiểm soát phiên sau Logout khi nhấn `driver.back()` (`TC-124`).
"""
from selenium.common.exceptions import WebDriverException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

try:
    from .base_page import BasePage
except ImportError:
    from pages.base_page import BasePage

from .cum1_cum4_cum5_locators import AffiliateCurrencyLocators, HomeAndHeaderLocators
from .elements import BasePageElement, TrackingValuePopulated


class AffiliateCurrencyPage(BasePage):
    BASE_URL = "https://tutorialsninja.com/demo/"
    AFFILIATE_ADD_URL = BASE_URL + "index.php?route=account/affiliate/add"
    AFFILIATE_EDIT_URL = BASE_URL + "index.php?route=account/affiliate/edit"
    TRACKING_URL = BASE_URL + "index.php?route=account/tracking"
    TRANSACTIONS_URL = BASE_URL + "index.php?route=account/transaction"

    company_box = BasePageElement(AffiliateCurrencyLocators.COMPANY_INPUT)
    cheque_payee_box = BasePageElement(AffiliateCurrencyLocators.CHEQUE_PAYEE_INPUT)
    paypal_email_box = BasePageElement(AffiliateCurrencyLocators.PAYPAL_EMAIL_INPUT)
    bank_name_box = BasePageElement(AffiliateCurrencyLocators.BANK_NAME_INPUT)
    bank_acc_name_box = BasePageElement(AffiliateCurrencyLocators.BANK_ACCOUNT_NAME_INPUT)
    bank_acc_num_box = BasePageElement(AffiliateCurrencyLocators.BANK_ACCOUNT_NUM_INPUT)
    tracking_code_box = BasePageElement(AffiliateCurrencyLocators.TRACKING_CODE_INPUT)

    def __init__(self, driver):
        super().__init__(driver)
        self.wait = WebDriverWait(driver, 12)

    def open_affiliate_form(self, is_initial_registration=False):
        target = self.AFFILIATE_ADD_URL if is_initial_registration else self.AFFILIATE_EDIT_URL
        self.driver.get(target)
        self.wait.until(EC.visibility_of_element_located(AffiliateCurrencyLocators.RADIO_CHEQUE))

    def submit_affiliate_cheque(self, payee_name, agree=True, is_initial=False):
        self.open_affiliate_form(is_initial_registration=is_initial)
        r = self.wait.until(EC.element_to_be_clickable(AffiliateCurrencyLocators.RADIO_CHEQUE))
        if not r.is_selected():
            r.click()
        self.cheque_payee_box = payee_name

        agree_cbs = self.driver.find_elements(*AffiliateCurrencyLocators.AGREE_ABOUT_US_CB)
        if agree_cbs and agree_cbs[0].is_displayed():
            if agree_cbs[0].is_selected() != agree:
                agree_cbs[0].click()

        self._click_continue_and_wait()

    def submit_affiliate_paypal(self, paypal_email, bypass_html5=True):
        self.open_affiliate_form(is_initial_registration=False)
        if bypass_html5:
            self.driver.execute_script(
                "document.querySelectorAll('form').forEach(f => f.setAttribute('novalidate', 'novalidate'));"
            )
        r = self.wait.until(EC.element_to_be_clickable(AffiliateCurrencyLocators.RADIO_PAYPAL))
        r.click()
        self.paypal_email_box = paypal_email
        self._click_continue_and_wait()

    def submit_affiliate_bank(self, bank_name="VCB", acc_name="NGUYEN VAN A", acc_num="0011009988"):
        self.open_affiliate_form(is_initial_registration=False)
        r = self.wait.until(EC.element_to_be_clickable(AffiliateCurrencyLocators.RADIO_BANK))
        r.click()
        self.bank_name_box = bank_name
        self.bank_acc_name_box = acc_name
        self.bank_acc_num_box = acc_num
        self._click_continue_and_wait()

    def _click_continue_and_wait(self):
        old_content = self.driver.find_element(By.ID, "content")
        btn = self.wait.until(EC.element_to_be_clickable(AffiliateCurrencyLocators.CONTINUE_BTN))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        btn.click()
        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located((By.ID, "content")))

    def get_default_tracking_code(self):
        self.driver.get(self.TRACKING_URL)
        self.wait.until(EC.visibility_of_element_located(AffiliateCurrencyLocators.TRACKING_CODE_INPUT))
        return self.tracking_code_box

    def generate_tracking_link_for_product(self, product_keyword="iMac"):
        self.driver.get(self.TRACKING_URL)
        gen = self.wait.until(EC.visibility_of_element_located(AffiliateCurrencyLocators.GENERATOR_INPUT))
        gen.clear()
        gen.click()
        gen.send_keys(product_keyword)

        item = self.wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, f"//ul[contains(@class,'dropdown-menu')]//a[contains(text(),'{product_keyword}')]")
            )
        )
        item.click()
        return self.wait.until(TrackingValuePopulated(AffiliateCurrencyLocators.TRACKING_LINK_AREA))

    def open_transactions_page_text(self):
        self.driver.get(self.TRANSACTIONS_URL)
        return self.wait.until(EC.presence_of_element_located((By.ID, "content"))).text

    def switch_currency(self, currency_code="EUR"):
        mapping = {
            "EUR": HomeAndHeaderLocators.CURRENCY_EUR,
            "GBP": HomeAndHeaderLocators.CURRENCY_GBP,
            "USD": HomeAndHeaderLocators.CURRENCY_USD,
        }
        old_content = self.driver.find_element(By.ID, "content")
        btn = self.wait.until(EC.element_to_be_clickable(HomeAndHeaderLocators.CURRENCY_BTN))
        btn.click()
        self.wait.until(EC.element_to_be_clickable(mapping[currency_code])).click()
        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located((By.ID, "content")))

    def get_header_currency_symbol(self):
        return self.wait.until(EC.visibility_of_element_located(HomeAndHeaderLocators.CURRENCY_BTN)).text.strip()

    def get_alert_success(self):
        els = self.driver.find_elements(By.CSS_SELECTOR, "div.alert.alert-success")
        return " | ".join(e.text.strip() for e in els if e.text.strip())

    def get_alert_danger(self):
        els = self.driver.find_elements(By.CSS_SELECTOR, "div.alert.alert-danger, div.alert.alert-warning")
        return " | ".join(e.text.strip() for e in els if e.text.strip())

    def get_field_errors(self):
        els = self.driver.find_elements(By.CLASS_NAME, "text-danger")
        return " | ".join(e.text.strip() for e in els if e.text.strip())
