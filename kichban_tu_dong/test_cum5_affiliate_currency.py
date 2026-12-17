# -*- coding: utf-8 -*-
"""
Bộ kịch bản kiểm thử tự động Cụm 5: Đối tác Affiliate, Tracking Link, Tiền tệ & Phiên Logout-Back
(15 ca tự động: TC-100 -> TC-113 và TC-124).
10 ca còn lại của Cụm 5 (TC-114..TC-123: Đo hiệu năng F12 Network Disable Cache, Rà mắt thẩm mỹ GUI/Responsive
Device Toolbar và Pentest XSS/SQLi) KHÔNG nằm trong code bài học Tuần 6-11 nên tách chuẩn sang Kiểm thử bằng tay.
"""
import os
import time
import pytest
from selenium.webdriver.common.by import By
from pages.account_page import AccountPage
from pages.product_page import ProductPage
from pages.cart_page import CartPage
from pages.affiliate_currency_page import AffiliateCurrencyPage

ANH_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "anh"))
os.makedirs(ANH_DIR, exist_ok=True)


@pytest.fixture(scope="module")
def aff_ctx():
    ts = int(time.time() * 1000)
    return {
        "email": f"n06_aff_{ts}@example.com",
        "password": "Test@1234",
        "registered": False,
        "activated": False,
        "tracking_url": "",
    }


def _login_affiliate_user(driver, aff_ctx):
    acc = AccountPage(driver)
    if not aff_ctx["registered"]:
        acc.open_register()
        acc.submit_register_form(
            firstname="Huy Phuong",
            lastname="Duong",
            email=aff_ctx["email"],
            telephone="0933445566",
            password=aff_ctx["password"],
        )
        aff_ctx["registered"] = True
    else:
        acc.open_login()
        acc.login(aff_ctx["email"], aff_ctx["password"])


def _ensure_affiliate_activated(driver, aff_ctx):
    _login_affiliate_user(driver, aff_ctx)
    if not aff_ctx["activated"]:
        aff = AffiliateCurrencyPage(driver)
        aff.submit_affiliate_cheque("N06 Partner", agree=True, is_initial=True)
        aff_ctx["activated"] = True


def test_tc102_affiliate_initial_block_without_agree_about_us(driver):
    """TC-102: Chặn đăng ký Affiliate lần đầu khi bỏ tích đồng ý điều khoản About Us."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(
        firstname="Temp Aff",
        lastname="N06",
        email=f"n06_noagree_{int(time.time()*1000)}@example.com",
    )
    aff = AffiliateCurrencyPage(driver)
    aff.submit_affiliate_cheque("N06 Partner", agree=False, is_initial=True)
    assert "Warning: You must agree to the About Us!" in aff.get_alert_danger()


def test_tc100_affiliate_activate_with_cheque_valid(driver, aff_ctx):
    """TC-100: Đăng ký kích hoạt Đối tác bán hàng (Affiliate) nhận Séc (Cheque)."""
    _login_affiliate_user(driver, aff_ctx)
    aff = AffiliateCurrencyPage(driver)
    aff.submit_affiliate_cheque("N06 Partner", agree=True, is_initial=True)
    assert "Success: Your account has been successfully updated." in aff.get_alert_success()
    aff_ctx["activated"] = True
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-100-L2.png"))


def test_tc101_affiliate_cheque_empty_payee_name_error(driver, aff_ctx):
    """TC-101: Chặn lưu Affiliate phương thức Cheque khi bỏ trống Payee Name."""
    _ensure_affiliate_activated(driver, aff_ctx)
    aff = AffiliateCurrencyPage(driver)
    aff.submit_affiliate_cheque("", agree=True, is_initial=False)
    assert "Cheque Payee Name required!" in aff.get_field_errors()


def test_tc103_affiliate_switch_to_paypal_valid(driver, aff_ctx):
    """TC-103: Đổi phương thức nhận hoa hồng Affiliate sang PayPal hợp lệ."""
    _ensure_affiliate_activated(driver, aff_ctx)
    aff = AffiliateCurrencyPage(driver)
    aff.submit_affiliate_paypal("n06_aff@example.com")
    assert "Success: Your account has been successfully updated." in aff.get_alert_success()


def test_tc104_affiliate_paypal_invalid_email_error(driver, aff_ctx):
    """TC-104: Chặn lưu Affiliate PayPal khi Email sai định dạng."""
    _ensure_affiliate_activated(driver, aff_ctx)
    aff = AffiliateCurrencyPage(driver)
    aff.submit_affiliate_paypal("email_paypal_sai", bypass_html5=True)
    assert "PayPal Email Address does not appear to be valid!" in aff.get_field_errors()


def test_tc105_affiliate_switch_to_bank_transfer_valid(driver, aff_ctx):
    """TC-105: Cấu hình nhận hoa hồng Affiliate qua Chuyển khoản (Bank Transfer)."""
    _ensure_affiliate_activated(driver, aff_ctx)
    aff = AffiliateCurrencyPage(driver)
    aff.submit_affiliate_bank("VCB", "NGUYEN VAN A", "0011009988")
    assert "Success: Your account has been successfully updated." in aff.get_alert_success()


def test_tc106_affiliate_bank_empty_account_fields_error(driver, aff_ctx):
    """TC-106: Chặn lưu Bank Transfer khi bỏ trống Account Name và Account Number."""
    _ensure_affiliate_activated(driver, aff_ctx)
    aff = AffiliateCurrencyPage(driver)
    aff.submit_affiliate_bank("VCB", "", "")
    errs = aff.get_field_errors()
    assert "Account Name required!" in errs and "Account Number required!" in errs


def test_tc107_affiliate_default_tracking_code_not_empty(driver, aff_ctx):
    """TC-107: Kiểm tra mã Your Tracking Code mặc định (get_attribute - Tuần 6 W1)."""
    _ensure_affiliate_activated(driver, aff_ctx)
    code = AffiliateCurrencyPage(driver).get_default_tracking_code()
    assert code is not None and len(code.strip()) >= 5


def test_tc108_affiliate_generate_tracking_link_imac(driver, aff_ctx):
    """TC-108: Sinh liên kết tiếp thị tự động qua Custom Wait __call__ TrackingValuePopulated (Tuần 7 - W2)."""
    _ensure_affiliate_activated(driver, aff_ctx)
    link = AffiliateCurrencyPage(driver).generate_tracking_link_for_product("iMac")
    aff_ctx["tracking_url"] = link
    assert "product_id=41" in link and "tracking=" in link
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-108-L2.png"))


def test_tc109_affiliate_open_generated_tracking_url(driver, aff_ctx):
    """TC-109: Truy cập URL Tracking Link vừa tạo dẫn đúng tới trang sản phẩm iMac."""
    _ensure_affiliate_activated(driver, aff_ctx)
    if not aff_ctx["tracking_url"]:
        aff_ctx["tracking_url"] = AffiliateCurrencyPage(driver).generate_tracking_link_for_product("iMac")
    driver.get(aff_ctx["tracking_url"])
    h1 = driver.find_element(By.CSS_SELECTOR, "#content h1").text.strip()
    assert h1 == "iMac"


def test_tc110_affiliate_transactions_balance_table(driver, aff_ctx):
    """TC-110: Kiểm tra trang lịch sử hoa hồng Your Transactions của Affiliate."""
    _ensure_affiliate_activated(driver, aff_ctx)
    txt = AffiliateCurrencyPage(driver).open_transactions_page_text()
    assert "Your current balance is:" in txt


def test_tc111_currency_switch_usd_to_euro_on_home(driver):
    """TC-111: Chuyển đổi tiền tệ từ USD ($) sang Euro (€) trên toàn Trang chủ."""
    prod = ProductPage(driver)
    prod.open_home()
    aff = AffiliateCurrencyPage(driver)
    aff.switch_currency("EUR")
    assert "€" in aff.get_header_currency_symbol()
    assert "€" in prod.get_header_cart_text()


def test_tc112_currency_switch_to_gbp_in_shopping_cart(driver):
    """TC-112: Chuyển đổi tiền tệ sang Bảng Anh (£ GBP) trong bảng Shopping Cart."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)
    cart.open_cart()
    aff = AffiliateCurrencyPage(driver)
    aff.switch_currency("GBP")
    rows = cart.get_cart_table_rows_data()
    assert "£" in rows[0]["unit_price"] and "£" in rows[0]["total"]


def test_tc113_currency_persists_across_pages_and_restore_usd(driver):
    """TC-113: Duy trì đơn vị tiền tệ Euro xuyên suốt phiên & trả về USD ($)."""
    aff = AffiliateCurrencyPage(driver)
    ProductPage(driver).open_home()
    aff.switch_currency("EUR")
    ProductPage(driver).open_product(43)
    assert "€" in driver.find_element(By.ID, "content").text
    aff.switch_currency("USD")
    assert "$" in aff.get_header_currency_symbol()


def test_tc124_session_invalidated_after_logout_on_browser_back(driver, aff_ctx):
    """
    TC-124: Kiểm soát phiên sau khi Logout rồi nhấn nút driver.back() trình duyệt
    (Đúng chuẩn chuyên đề Cookie phiên đăng nhập & lịch sử back/current_url - Tuần 8 W4).
    """
    _ensure_affiliate_activated(driver, aff_ctx)
    driver.get(AccountPage.EDIT_URL)
    assert "route=account/edit" in driver.current_url

    driver.get(AccountPage.LOGOUT_URL)
    driver.back()
    driver.refresh()
    assert "route=account/login" in driver.current_url
