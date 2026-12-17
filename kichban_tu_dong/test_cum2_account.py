# -*- coding: utf-8 -*-
"""
Bộ kịch bản kiểm thử tự động Cụm 2: Đăng ký, Đăng nhập & Quản lý Tài khoản (25 ca: TC-25 -> TC-49).
Áp dụng đầy đủ kiến thức thực hành Tuần 6 -> Tuần 11:
- Tuần 6 (W1, W2): Phím đặc biệt `Keys.TAB`, `Keys.ENTER`, `get_attribute('value')`, `Select`, `is_selected()`, `is_enabled()`.
- Tuần 7 (W1, W2, W3, W4): `WebDriverWait`, Custom Wait `__call__` (`ZoneOptionsLoaded`), JS Alert `switch_to.alert`, `EC.url_contains`.
- Tuần 8 (W3, W4): Cuộn `execute_script`, chụp màn hình `save_screenshot` + `element.screenshot()`, kiểm tra Cookie phiên (`get_cookies`).
- Tuần 11: Tổ chức Page Object chuẩn (`cum2_cum3_locators.py`, `elements.py`, `LoginPage`, `AccountPage`).
"""
import os
import time
import pytest
from pages.login_page import LoginPage
from pages.account_page import AccountPage
from pages.cum2_cum3_locators import CommonNavLocators

ANH_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "anh"))
os.makedirs(ANH_DIR, exist_ok=True)


@pytest.fixture(scope="module")
def shared_account():
    """Tài khoản dùng chung khởi tạo từ TC-25 cho các ca kiểm tra trùng Email và Đăng nhập."""
    ts = int(time.time() * 1000)
    return {
        "email": f"n06_cum2_{ts}@example.com",
        "password": "Test@1234",
        "created": False,
    }


def _ensure_shared_account(driver, shared_account):
    if not shared_account["created"]:
        acc = AccountPage(driver)
        acc.open_register()
        acc.submit_register_form(
            firstname="Tung Anh",
            lastname="Nguyen",
            email=shared_account["email"],
            telephone="0912345678",
            password=shared_account["password"],
        )
        shared_account["created"] = True
        acc.ensure_logged_out()


# ==============================================================================
# KBA-05: KIỂM TRA BIÊN 3 ĐIỂM ĐĂNG KÝ HỌ TÊN, EMAIL & SỐ ĐIỆN THOẠI (TC-25..TC-35: 11 CA)
# Lệnh lọc KBA-05: pytest kichban_tu_dong/test_cum2_account.py -k "register_name or register_phone or tc25 or tc30" -v
# ==============================================================================

def test_tc25_register_valid_standard(driver, shared_account):
    """TC-25: Đăng ký tài khoản mới thành công với bộ dữ liệu chuẩn hợp lệ."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(
        firstname="Tung Anh",
        lastname="Nguyen",
        email=shared_account["email"],
        telephone="0912345678",
        password=shared_account["password"],
    )
    assert acc.is_account_created(), f"Đăng ký chuẩn thất bại. URL: {driver.current_url}"
    assert len(acc.get_session_cookie_names()) > 0
    shared_account["created"] = True
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-25-L2.png"))


def test_tc26_register_name_empty_min_minus_1(driver):
    """TC-26: Kiểm tra biên dưới rỗng Họ (First Name = 0 ký tự) khi đăng ký."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(firstname="")
    assert not acc.is_account_created()
    assert "First Name must be between 1 and 32 characters!" in acc.get_all_field_errors()


def test_tc27_register_name_min_1_char(driver):
    """TC-27: Kiểm tra biên dưới hợp lệ Họ (First Name = 1 ký tự)."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(firstname="A")
    assert acc.is_account_created(), f"Mốc biên 1 ký tự bị từ chối: {acc.get_all_field_errors()}"


def test_tc28_register_name_max_32_chars(driver):
    """TC-28: Kiểm tra biên trên hợp lệ Họ (First Name = 32 ký tự)."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(firstname="A" * 32)
    assert acc.is_account_created(), f"Mốc biên 32 ký tự bị từ chối: {acc.get_all_field_errors()}"


def test_tc29_register_name_over_max_33_chars(driver):
    """TC-29: Kiểm tra vượt biên trên Họ (First Name = 33 ký tự)."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(firstname="A" * 33)
    assert not acc.is_account_created()
    assert "First Name must be between 1 and 32 characters!" in acc.get_all_field_errors()


def test_tc30_register_invalid_email_domain(driver):
    """TC-30: Từ chối đăng ký khi địa chỉ Email sai cấu trúc tên miền."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(email="n06_thieu_domain@invalid", bypass_html5=True)
    assert not acc.is_account_created()
    assert "E-Mail Address does not appear to be valid!" in acc.get_all_field_errors()


def test_tc31_register_phone_under_min_2_digits(driver):
    """TC-31: Kiểm tra dưới biên dưới Số điện thoại (2 chữ số)."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(telephone="09")
    assert not acc.is_account_created()
    assert "Telephone must be between 3 and 32 characters!" in acc.get_all_field_errors()


def test_tc32_register_phone_min_3_digits(driver):
    """TC-32: Kiểm tra tại biên dưới hợp lệ Số điện thoại (3 chữ số)."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(telephone="091")
    assert acc.is_account_created(), f"Mốc SĐT 3 chữ số bị từ chối: {acc.get_all_field_errors()}"


def test_tc33_register_phone_max_32_digits(driver):
    """TC-33: Kiểm tra tại biên trên hợp lệ Số điện thoại (32 chữ số)."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(telephone="0" * 32)
    assert acc.is_account_created(), f"Mốc SĐT 32 chữ số bị từ chối: {acc.get_all_field_errors()}"


def test_tc34_register_phone_over_max_33_digits(driver):
    """TC-34: Kiểm tra vượt biên trên Số điện thoại (33 chữ số)."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(telephone="0" * 33)
    assert not acc.is_account_created()
    assert "Telephone must be between 3 and 32 characters!" in acc.get_all_field_errors()


def test_tc35_register_phone_reject_letters_and_symbols(driver):
    """
    TC-35: Từ chối khi nhập chữ cái/ký tự đặc biệt vào Số điện thoại ('abcdef@#$').
    Phát hiện BUG-05 thực tế trên OpenCart 3.0 và chụp ảnh màn hình + phần tử tiêu đề (Tuần 8 - W3).
    """
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(telephone="abcdef@#$")
    if acc.is_account_created():
        driver.save_screenshot(os.path.join(ANH_DIR, "BUG-05.png"))
        acc.capture_element_screenshot(
            CommonNavLocators.CONTENT_CONTAINER, os.path.join(ANH_DIR, "BUG-05-element.png")
        )
    assert not acc.is_account_created(), (
        "BUG-05: Hệ thống vẫn tạo tài khoản thành công khi ô Telephone nhập chữ và ký tự đặc biệt 'abcdef@#$'!"
    )


# ==============================================================================
# KBA-06: KIỂM TRA BIÊN MẬT KHẨU (3, 4, 20, 21), TRÙNG EMAIL & POLICY (TC-36..TC-42: 7 CA)
# Lệnh lọc KBA-06: pytest kichban_tu_dong/test_cum2_account.py -k "password or duplicate or policy" -v
# ==============================================================================

def test_tc36_password_under_min_3_chars(driver):
    """TC-36: Kiểm tra dưới biên dưới Mật khẩu (3 ký tự)."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(password="123", confirm="123")
    assert not acc.is_account_created()
    assert "Password must be between 4 and 20 characters!" in acc.get_all_field_errors()


def test_tc37_password_min_4_chars(driver):
    """TC-37: Kiểm tra tại biên dưới hợp lệ Mật khẩu (4 ký tự)."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(password="1234", confirm="1234")
    assert acc.is_account_created(), f"Mật khẩu 4 ký tự bị từ chối: {acc.get_all_field_errors()}"


def test_tc38_password_max_20_chars(driver):
    """TC-38: Kiểm tra tại biên trên hợp lệ Mật khẩu (20 ký tự)."""
    acc = AccountPage(driver)
    acc.open_register()
    pw20 = "A1b2" * 5
    acc.submit_register_form(password=pw20, confirm=pw20)
    assert acc.is_account_created(), f"Mật khẩu 20 ký tự bị từ chối: {acc.get_all_field_errors()}"


def test_tc39_password_over_max_21_chars(driver):
    """TC-39: Kiểm tra vượt biên trên Mật khẩu (21 ký tự)."""
    acc = AccountPage(driver)
    acc.open_register()
    pw21 = ("A1b2" * 5) + "Z"
    acc.submit_register_form(password=pw21, confirm=pw21)
    if acc.is_account_created():
        driver.save_screenshot(os.path.join(ANH_DIR, "BUG-06.png"))
    assert not acc.is_account_created(), (
        "BUG-06: Hệ thống không chặn mật khẩu vượt quá 20 ký tự (21 ký tự vẫn tạo tài khoản thành công)!"
    )
    assert "Password must be between 4 and 20 characters!" in acc.get_all_field_errors()


def test_tc40_password_confirm_mismatch(driver):
    """TC-40: Báo lỗi khi Password Confirm không khớp với Password."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(password="Test@1234", confirm="Test@9999")
    assert not acc.is_account_created()
    assert "Password confirmation does not match password!" in acc.get_all_field_errors()


def test_tc41_duplicate_registered_email(driver, shared_account):
    """TC-41: Chặn đăng ký mới khi dùng lại địa chỉ Email đã tồn tại."""
    _ensure_shared_account(driver, shared_account)
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(email=shared_account["email"])
    assert not acc.is_account_created()
    assert "Warning: E-Mail Address is already registered!" in acc.get_alert_danger_text()


def test_tc42_policy_checkbox_unchecked(driver):
    """TC-42: Chặn đăng ký khi bỏ tích checkbox đồng ý Privacy Policy."""
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(agree=False)
    assert not acc.is_account_created()
    assert "Warning: You must agree to the Privacy Policy!" in acc.get_alert_danger_text()


# ==============================================================================
# KBA-07: ĐĂNG NHẬP (LOGINPAGE), KHÓA TẠM, QUÊN MK & SỔ ĐỊA CHỈ (TC-43..TC-49: 7 CA)
# Lệnh lọc KBA-07: pytest kichban_tu_dong/test_cum2_account.py -k "login or forgot or profile or address" -v
# ==============================================================================

def test_tc43_login_valid_with_tab_and_enter_keys(driver, shared_account):
    """
    TC-43: Đăng nhập thành công qua LoginPage (Tuần 11) bằng tổ hợp phím `Keys.TAB` & `Keys.ENTER`
    (Tuần 6 - W1) và kiểm tra Cookie phiên đăng nhập `OCSESSID` (Tuần 8 - W4).
    """
    _ensure_shared_account(driver, shared_account)
    login_pg = LoginPage(driver)
    login_pg.open_login_page()
    login_pg.login_with_credentials(
        shared_account["email"], shared_account["password"], submit_with_enter=True
    )
    assert login_pg.is_at_my_account_dashboard(), f"Đăng nhập thất bại, URL: {driver.current_url}"
    assert "OCSESSID" in login_pg.get_session_cookie_names() or len(driver.get_cookies()) > 0
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-43-L2.png"))


def test_tc44_login_wrong_pass(driver, shared_account):
    """TC-44: Từ chối đăng nhập khi đúng Email nhưng sai Mật khẩu."""
    _ensure_shared_account(driver, shared_account)
    temp_email = f"n06_wrongpw_{int(time.time() * 1000)}@example.com"
    acc = AccountPage(driver)
    acc.open_register()
    acc.submit_register_form(email=temp_email, password="Test@1234")

    login_pg = LoginPage(driver)
    login_pg.open_login_page()
    login_pg.login_with_credentials(temp_email, "SaiMatKhau123", submit_with_enter=False)
    assert not login_pg.is_at_my_account_dashboard()
    assert "No match for E-Mail Address and/or Password" in login_pg.get_danger_banner_text()


def test_tc45_login_empty_credentials(driver):
    """TC-45: Từ chối đăng nhập khi bỏ trống cả hai ô Email và Password (xóa sạch Cookie trước khi thử)."""
    login_pg = LoginPage(driver)
    login_pg.open_login_page()
    login_pg.clear_all_browser_cookies()
    login_pg.login_with_credentials("", "")
    assert not login_pg.is_at_my_account_dashboard()
    danger = login_pg.get_danger_banner_text()
    assert ("No match for E-Mail Address and/or Password" in danger) or ("exceeded allowed number" in danger)


def test_tc46_login_lockout_after_6_failed_attempts(driver):
    """TC-46: Khóa tạm thời khi đăng nhập sai mật khẩu liên tiếp 6 lần."""
    login_pg = LoginPage(driver)
    lock_email = f"n06_lock_{int(time.time() * 1000)}@example.com"
    login_pg.open_login_page()
    for _ in range(6):
        login_pg.login_with_credentials(lock_email, "WrongPass@999")
    danger = login_pg.get_danger_banner_text()
    assert "exceeded allowed number of login attempts" in danger, f"Thông báo thực tế: {danger}"


def test_tc47_forgot_unregistered_and_valid_email(driver, shared_account):
    """TC-47: Khôi phục mật khẩu qua liên kết Forgotten Password với Email lạ vs Email hợp lệ."""
    _ensure_shared_account(driver, shared_account)
    login_pg = LoginPage(driver)
    login_pg.reset_session_via_logout_and_cookies()

    login_pg.request_password_reset(f"chua_dk_{int(time.time())}@example.com")
    assert "The E-Mail Address was not found in our records" in login_pg.get_danger_banner_text()

    login_pg.request_password_reset(shared_account["email"])
    assert "An email with a confirmation link has been sent" in login_pg.get_success_banner_text()


def test_tc48_profile_update_and_change_pass(driver, shared_account):
    """TC-48: Cập nhật Họ tên, SĐT (kiểm tra get_attribute) và Đổi mật khẩu trong My Account."""
    _ensure_shared_account(driver, shared_account)
    acc = AccountPage(driver)
    acc.open_login()
    acc.login(shared_account["email"], shared_account["password"])
    assert acc.is_logged_in_dashboard()

    acc.update_profile_info("Tung Anh Updated", "Nguyen", "0988776655")
    assert "Your account has been successfully updated" in acc.get_alert_success_text()

    acc.change_password("NewPass@2026")
    assert "Your password has been successfully updated" in acc.get_alert_success_text()
    acc.change_password(shared_account["password"])
    assert "Your password has been successfully updated" in acc.get_alert_success_text()


def test_tc49_address_book_add_and_block_default_delete(driver, shared_account):
    """
    TC-49: Thêm địa chỉ mới (dùng Select + Custom Wait __call__ ZoneOptionsLoaded)
    và chặn xóa Địa chỉ mặc định trong Address Book.
    """
    _ensure_shared_account(driver, shared_account)
    acc = AccountPage(driver)
    acc.open_login()
    acc.login(shared_account["email"], shared_account["password"])

    acc.add_new_address(address1="12 Chua Boc, Dong Da", city="Ha Noi", set_default=True)
    assert "Your address has been successfully added" in acc.get_alert_success_text()

    acc.try_delete_first_address()
    danger = acc.get_alert_danger_text()
    assert (
        "You must have at least one address!" in danger
        or "You can not delete your default address!" in danger
    ), f"Không chặn xóa địa chỉ mặc định: {danger}"
