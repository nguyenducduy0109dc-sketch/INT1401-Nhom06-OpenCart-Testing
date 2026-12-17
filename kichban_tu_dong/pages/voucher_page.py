# -*- coding: utf-8 -*-
"""
VoucherPage nâng cấp theo chuẩn Tuần 6 -> Tuần 11:
- Tuần 11 (Mục 6.3): Sử dụng `BasePageElement` cho toàn bộ các trường Gift Certificate.
- Tuần 6 (W2): Kiểm tra `is_selected()`, `is_enabled()` trên radio Theme & checkbox Non-refundable.
- Tuần 7 (W4): Dùng `EC.staleness_of` đảm bảo trang đã xử lý xong sau khi bấm Continue.
"""
from selenium.common.exceptions import WebDriverException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

try:
    from .base_page import BasePage
except ImportError:
    from pages.base_page import BasePage

from .cum1_cum4_cum5_locators import VoucherPageLocators
from .elements import BasePageElement


class VoucherPage(BasePage):
    BASE_URL = "https://tutorialsninja.com/demo/"
    VOUCHER_URL = BASE_URL + "index.php?route=account/voucher"

    recipient_name = BasePageElement(VoucherPageLocators.TO_NAME)
    recipient_email = BasePageElement(VoucherPageLocators.TO_EMAIL)
    sender_name = BasePageElement(VoucherPageLocators.FROM_NAME)
    sender_email = BasePageElement(VoucherPageLocators.FROM_EMAIL)
    message_text = BasePageElement(VoucherPageLocators.MESSAGE_AREA)
    amount_value = BasePageElement(VoucherPageLocators.AMOUNT_INPUT)

    def __init__(self, driver):
        super().__init__(driver)
        self.wait = WebDriverWait(driver, 12)

    def open_voucher_page(self):
        self.driver.get(self.VOUCHER_URL)
        self.wait.until(EC.visibility_of_element_located(VoucherPageLocators.TO_NAME))

    def purchase_gift_certificate(
        self,
        amount="50.00",
        to_name="Nguoi Nhan N06",
        to_email="nhan_n06@example.com",
        from_name="Nguoi Gui N06",
        from_email="gui_n06@example.com",
        agree=True,
        bypass_html5=False,
    ):
        self.open_voucher_page()
        if bypass_html5:
            self.driver.execute_script(
                "document.querySelectorAll('form').forEach(f => f.setAttribute('novalidate', 'novalidate'));"
            )

        self.recipient_name = to_name
        self.recipient_email = to_email
        self.sender_name = from_name
        self.sender_email = from_email

        theme_radio = self.wait.until(EC.element_to_be_clickable(VoucherPageLocators.THEME_BIRTHDAY_RADIO))
        if not theme_radio.is_selected():
            theme_radio.click()

        self.message_text = "Tang phieu qua tang kiem thu DT05"
        self.amount_value = str(amount)

        cb = self.wait.until(EC.presence_of_element_located(VoucherPageLocators.AGREE_CHECKBOX))
        assert cb.is_enabled()
        if cb.is_selected() != agree:
            cb.click()

        old_content = self.driver.find_element(By.ID, "content")
        btn = self.wait.until(EC.element_to_be_clickable(VoucherPageLocators.CONTINUE_BTN))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        btn.click()

        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located((By.ID, "content")))

    def is_purchase_submitted_success(self):
        content_txt = self.driver.find_element(By.ID, "content").text
        return (
            "route=account/voucher/success" in self.driver.current_url
            or "Thank you for purchasing a gift certificate" in content_txt
        )

    def get_field_errors(self):
        els = self.driver.find_elements(*VoucherPageLocators.FIELD_DANGER)
        return " | ".join(e.text.strip() for e in els if e.text.strip())

    def get_danger_banner(self):
        els = self.driver.find_elements(*VoucherPageLocators.ALERT_DANGER)
        return " | ".join(e.text.strip() for e in els if e.text.strip())
