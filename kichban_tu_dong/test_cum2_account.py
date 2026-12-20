"""Cụm 2 • TC-25 đến TC-49. Mỗi test có phiên Chrome riêng."""
from base64 import b64decode
from datetime import datetime
from math import ceil
from secrets import token_hex
from pathlib import Path
import os
import re
from uuid import uuid4

import pytest
from selenium.common.exceptions import TimeoutException

from pages.account_page import CustomerPage
from pages.cum2_cum3_locators import (CommonNavLocators, LoginPageLocators,
                                      RegisterAccountLocators)

# Tài khoản demo tạm thời. Mỗi mật khẩu thử dài 14 ký tự.
PASSWORD = "Aa1!" + token_hex(5)
NEW = "Bb2!" + token_hex(5)
OTHER = "Cc3!" + token_hex(5)
LIMIT = "Password must be between 4 and 20 characters!"
NAME = "Last Name must be between 1 and 32 characters!"
MISMATCH = "Password confirmation does not match password!"
WRONG = "No match for E-Mail Address and/or Password."
HOME = "12 Chua Boc"
PRIMARY = "25 Thai Ha"
SECOND = "18 Lang Ha"


def fresh_email():
    return f"n06_{datetime.now():%Y%m%d%H%M%S}_{uuid4().hex[:8]}@example.com"


def capture_page(driver, path):
    """Chụp toàn bộ tài liệu Chrome, kể cả trường nằm dưới vùng hiển thị."""
    size = driver.execute_cdp_cmd("Page.getLayoutMetrics", {})["cssContentSize"]
    clip = dict(x=0, y=0, width=ceil(size["width"]), height=ceil(size["height"]), scale=1)
    shot = driver.execute_cdp_cmd("Page.captureScreenshot", {
        "format": "png", "captureBeyondViewport": True, "clip": clip,
    })
    path.write_bytes(b64decode(shot["data"], validate=True))


@pytest.fixture
def page(driver, request):
    current = CustomerPage(driver)
    run = re.sub(r"[^a-zA-Z0-9_-]", "_", request.config.getoption("--round"))
    folder = Path(__file__).resolve().parents[1] / "anh" / "cum2" / run
    folder.mkdir(parents=True, exist_ok=True)
    code = request.node.name.split("_")[1][2:]

    def capture(label):
        capture_page(driver, folder / f"TC-{code}-{label}.png")

    current.evidence_folder = folder
    current.capture = capture
    try:
        yield current
    finally:
        if code != "40":
            capture("ket-qua")


def create(page):
    email = fresh_email()
    page.register(email, PASSWORD)
    page.require_page("success")
    assert page.get_h1_text() == "Your Account Has Been Created!"
    page.follow("Continue")
    page.dashboard()
    return email


@pytest.fixture(scope="module")
def accounts():
    # Chỉ chia sẻ tài khoản đọc. Chạy lẻ cũng tự tạo được dữ liệu.
    return {}


@pytest.fixture
def existing(page, accounts):
    if "email" not in accounts:
        email = create(page)
        page.sign_out()
        accounts["email"] = email
    return accounts["email"]


def sign_in(page, email, password=PASSWORD, enter=False):
    page.open_login_page(reset_session=False)
    page.login_with_credentials(email, password, submit_with_enter=enter)
    page.dashboard()


def rejected(page, message, field=None, **changes):
    page.register(changes.pop("email", fresh_email()),
                  changes.pop("password", PASSWORD), **changes)
    if page.route() == "account/success" and message == LIMIT:
        pytest.fail("Hệ thống tạo tài khoản dù mật khẩu nằm ngoài giới hạn 4–20 ký tự.")
    page.require_page("register")
    page.expect_error(message, field)


# KBA-05 • YC-07
def test_tc25_register_and_open_profile(page):
    email = create(page)
    assert page.profile() == ("Minh", "Nguyen", email, "0912345678")


def test_tc26_register_missing_lastname(page):
    rejected(page, NAME, "lastname", last="")


def test_tc27_register_duplicate_email(page, existing):
    rejected(page, "Warning: E-Mail Address is already registered!", email=existing)


def test_tc28_register_email_missing_at(page):
    page.register("minh.example.com", PASSWORD, native_error=True)
    page.require_page("register")
    box = page.find_visible(RegisterAccountLocators.EMAIL_INPUT)
    assert box.get_property("value") == "minh.example.com"
    assert page.driver.execute_script("return arguments[0].validity.typeMismatch", box)
    message = box.get_property("validationMessage")
    assert "@" in message, message
    print(message)


def test_tc29_register_policy_unchecked(page):
    rejected(page, "Warning: You must agree to the Privacy Policy!", agree=False)


def test_tc30_register_confirm_mismatch(page):
    rejected(page, MISMATCH, "confirm", confirm=OTHER)


def test_tc31_register_phone_two_characters(page):
    rejected(page, "Telephone must be between 3 and 32 characters!", "telephone", phone="09")


def test_tc32_register_password_three(page):
    rejected(page, LIMIT, "password", password="123")


def test_tc33_register_password_twenty_one(page):
    """BUG-06. Giữ kỳ vọng 4–20 theo thông báo trên trang đăng ký."""
    password = "A1b2" * 5 + "Z"
    assert len(password) == 21
    rejected(page, LIMIT, "password", password=password)


# KBA-06 • YC-08, YC-09, YC-10
def test_tc34_login_click(page, existing):
    sign_in(page, existing)


def test_tc35_login_wrong_password(page, existing):
    page.open_login_page(reset_session=False)
    page.login(existing, OTHER)
    page.require_page("login")
    page.expect_error(WRONG)


def test_tc36_login_empty(page):
    page.open_login_page(reset_session=False)
    assert page.email_input == page.password_input == ""
    page.login("", "")
    page.require_page("login")
    page.expect_error(WRONG)


def test_tc37_login_enter(page, existing):
    sign_in(page, existing, enter=True)


def test_tc38_logout_confirmation(page, existing):
    sign_in(page, existing)
    assert page.profile()[2] == existing
    page.sign_out()
    assert page.get_h1_text() == "Account Logout"
    assert "You have been logged off your account." in page.find_visible(
        CommonNavLocators.CONTENT_CONTAINER).text


def test_tc39_logout_revisit_account(page, existing):
    sign_in(page, existing)
    saved = page.driver.current_url
    page.sign_out()
    page.capture("logout")
    page.driver.get(saved)
    page.require_page("login")
    assert "Returning Customer" in page.find_visible(CommonNavLocators.CONTENT_CONTAINER).text
    page.find_visible(LoginPageLocators.EMAIL_INPUT)
    page.find_visible(LoginPageLocators.PASSWORD_INPUT)
    assert not page.is_at_my_account_dashboard()


def valid_mailbox(value):
    """Kiểm tra sơ bộ định dạng, không khẳng định hộp thư tồn tại."""
    value = value.strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", value):
        return False
    return value.rsplit("@", 1)[1].lower() not in {"example.com", "example.net", "example.org"}


def reset_banner(driver):
    for locator in (CommonNavLocators.ALERT_DANGER, CommonNavLocators.ALERT_SUCCESS):
        for banner in driver.find_elements(*locator):
            if banner.is_displayed() and banner.text.strip():
                return locator, banner
    return False


@pytest.mark.skipif(
    os.getenv("N06_CONFIRM_MAIL") != "1" or not valid_mailbox(os.getenv("N06_RESET_EMAIL", "")),
    reason="TC-40 cần email thử hợp lệ, đã đăng ký và N06_CONFIRM_MAIL=1. Xem CUM2.md.",
)
def test_tc40_forgot_registered_mailbox(page, pytestconfig):
    """Chỉ người kiểm thử mới xác nhận được thư trong hộp thư đã đăng ký."""
    if pytestconfig.getoption("capture") != "no":
        pytest.skip("TC-40 cần chạy riêng với -s để xác nhận thư.")
    email = os.environ["N06_RESET_EMAIL"].strip()
    print("Bắt đầu kiểm tra thư lúc", datetime.now().isoformat(timespec="seconds"))
    page.request_password_reset(email)
    try:
        locator, banner = page.wait.until(reset_banner)
    except TimeoutException:
        pytest.fail("TC-40 không thấy phản hồi thành công hoặc cảnh báo. Kiểm tra trang và locator.")
    if locator == CommonNavLocators.ALERT_DANGER:
        pytest.fail("TC-40 bị từ chối trên website. Kiểm tra email đã đăng ký và cảnh báo.")
    if "An email with a confirmation link has been sent" not in banner.text:
        pytest.fail("TC-40 nhận thông báo khác dự kiến. Kiểm tra nội dung trước khi kết luận.")
    # Chỉ lưu vùng thông báo nếu không chứa địa chỉ email.
    if "@" not in banner.text:
        path = page.evidence_folder / "TC-40-thong-bao.png"
        if not banner.screenshot(str(path)):
            pytest.fail("Không lưu được ảnh thông báo TC-40.")
    while True:
        try:
            result = input("Có thư mới đúng người nhận, chứa liên kết đặt lại? [yes/no/blocked] ").strip().lower()
        except EOFError:
            pytest.skip("TC-40 chưa có xác nhận hộp thư.")
        if result == "yes":
            return
        if result == "blocked":
            pytest.skip("BLOCKED: chưa thể xác minh điều kiện gửi và nhận thư.")
        if result == "no":
            pytest.fail("TC-40 không nhận được thư hợp lệ trong điều kiện thử đã xác nhận.")
        print("Chỉ nhập yes, no hoặc blocked. Không nhập mật khẩu, OTP hay liên kết.")


def test_tc41_forgot_unregistered(page):
    page.request_password_reset(fresh_email())
    page.require_page("forgotten")
    page.expect_error("The E-Mail Address was not found in our records")
    assert page.find_clickable(LoginPageLocators.EMAIL_INPUT).is_enabled()


# KBA-07 • YC-11, YC-12, YC-13
def test_tc42_profile_save_phone(page):
    email = create(page)
    before = page.profile()
    assert before == ("Minh", "Nguyen", email, "0912345678")
    page.telephone = "0988776655"
    page.submit_form()
    page.expect_success("Your account has been successfully updated")
    page.capture("da-luu")
    assert page.profile() == before[:3] + ("0988776655",)


def test_tc43_profile_keep_lastname(page):
    page.register(fresh_email(), PASSWORD, phone="0988776655")
    page.require_page("success")
    page.follow("Continue")
    before = page.profile()
    assert before[1] == "Nguyen"
    page.capture("truoc-sua")
    page.lastname = ""
    page.submit_form()
    page.require_page("edit")
    page.expect_error(NAME, "lastname")
    page.capture("loi")
    assert page.profile() == before


def test_tc44_password_change_and_login(page):
    email = create(page)
    page.follow("Change your password")
    page.password = page.confirm_password = NEW
    page.submit_form()
    page.expect_success("Your password has been successfully updated")
    page.capture("da-doi")
    page.sign_out()
    sign_in(page, email, NEW)


def test_tc45_password_confirm_mismatch(page, existing):
    sign_in(page, existing)
    page.follow("Change your password")
    page.password, page.confirm_password = NEW, OTHER
    page.submit_form()
    page.require_page("password")
    page.expect_error(MISMATCH, "confirm")


@pytest.fixture
def book(page):
    create(page)
    page.book()
    assert page.addresses() == []
    return page


def check_book(page, *streets):
    rows = page.addresses()
    assert len(rows) == len(streets), rows
    for street in streets:
        assert sum(street in row.splitlines() for row in rows) == 1, rows
    for row in rows:
        assert all(part in row for part in ("Minh Nguyen", "Ha Noi 100000", "Viet Nam")), row


def test_tc46_address_add_first(book):
    book.new_address(HOME, True)
    book.capture("them")
    book.driver.refresh()
    check_book(book, HOME)


def test_tc47_address_edit(book):
    book.new_address(HOME, True)
    book.address_action(HOME, "Edit")
    assert book.address_1 == HOME
    book.address_1 = PRIMARY
    book.submit_form()
    book.expect_success("Your address has been successfully updated")
    book.capture("sua")
    book.driver.refresh()
    check_book(book, PRIMARY)
    assert HOME not in book.addresses()[0]


@pytest.fixture
def two_addresses(book):
    book.new_address(PRIMARY, True)
    book.new_address(SECOND, False)
    check_book(book, PRIMARY, SECOND)
    assert book.is_default(PRIMARY)
    assert not book.is_default(SECOND)
    book.capture("truoc-xoa")
    return book


def test_tc48_address_delete_secondary(two_addresses):
    page = two_addresses
    page.address_action(SECOND, "Delete")
    page.expect_success("Your address has been successfully deleted")
    page.capture("da-xoa")
    page.driver.refresh()
    check_book(page, PRIMARY)
    assert SECOND not in page.addresses()[0]


def test_tc49_address_keep_default(two_addresses):
    page = two_addresses
    page.address_action(PRIMARY, "Delete")
    page.expect_error("You can not delete your default address!")
    page.capture("canh-bao")
    page.book()
    check_book(page, PRIMARY, SECOND)
