from .base_page import BasePage
from .locators import VoucherLocators


class VoucherPage(BasePage):
    def open_voucher_page(self):
        self.open_url("index.php?route=account/voucher")
        self.find_visible(VoucherLocators.TO_NAME)

    def submit_voucher(
        self,
        amount,
        to_name="User N06A",
        to_email="n06_recv@example.com",
        from_name="User N06B",
        from_email="n06_send@example.com",
        theme="birthday",
        agree=True,
    ):
        self.type_text(VoucherLocators.TO_NAME, to_name)
        self.type_text(VoucherLocators.TO_EMAIL, to_email)
        self.type_text(VoucherLocators.FROM_NAME, from_name)
        self.type_text(VoucherLocators.FROM_EMAIL, from_email)

        themes = self.driver.find_elements(*VoucherLocators.THEME_ANY)
        if themes:
            if theme == "christmas" and len(themes) > 1:
                themes[1].click()
            else:
                themes[0].click()

        self.type_text(VoucherLocators.AMOUNT_INPUT, amount)

        agree_cb = self.find_clickable(VoucherLocators.AGREE_CHECKBOX)
        if agree and not agree_cb.is_selected():
            agree_cb.click()

        self.click(VoucherLocators.CONTINUE_BTN)
        self.wait_page_ready()

    def get_amount_error_text(self):
        errors = self.driver.find_elements(*VoucherLocators.FIELD_ERROR_DANGER)
        return " ".join(e.text.strip() for e in errors if e.text.strip())
