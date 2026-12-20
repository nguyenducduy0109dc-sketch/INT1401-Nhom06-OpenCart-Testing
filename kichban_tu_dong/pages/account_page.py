# -*- coding: utf-8 -*-
"""
AccountPage phụ trách Đăng ký tài khoản, Sửa hồ sơ, Đổi mật khẩu & Sổ địa chỉ (Cụm 2).
Tích hợp các bài thực hành Tuần 6 -> Tuần 11:
- Tuần 6 (W1, W2): `BasePageElement` (`clear`, `send_keys`, `get_attribute`), `Select` (`select_by_visible_text`,
  `first_selected_option`, `options`), ô đánh dấu `is_selected()`, `is_enabled()`.
- Tuần 7 (W2, W3, W4): Điều kiện chờ tự viết `ZoneOptionsLoaded` (`__call__`), xử lý hộp thoại xác nhận
  JavaScript `EC.alert_is_present` + `switch_to.alert.accept()`, kiểm tra `EC.url_contains` & `current_url`.
- Tuần 8 (W3): Cuộn trang bằng `execute_script("arguments[0].scrollIntoView...", el)` và chụp ảnh phần tử `element.screenshot()`.
"""
import time
from selenium.common.exceptions import WebDriverException, TimeoutException, NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

from .login_page import LoginPage
from .cum2_cum3_locators import RegisterAccountLocators, CommonNavLocators
from .elements import BasePageElement, ZoneOptionsLoaded


class AccountPage(LoginPage):
    REGISTER_URL = LoginPage.BASE_URL + "index.php?route=account/register"
    EDIT_URL = LoginPage.BASE_URL + "index.php?route=account/edit"
    PASSWORD_URL = LoginPage.BASE_URL + "index.php?route=account/password"
    ADDRESS_LIST_URL = LoginPage.BASE_URL + "index.php?route=account/address"
    ADDRESS_ADD_URL = LoginPage.BASE_URL + "index.php?route=account/address/add"

    # Page Elements theo chuẩn mục 6.3 (Tuần 11)
    firstname = BasePageElement(RegisterAccountLocators.FIRSTNAME_INPUT)
    lastname = BasePageElement(RegisterAccountLocators.LASTNAME_INPUT)
    email = BasePageElement(RegisterAccountLocators.EMAIL_INPUT)
    telephone = BasePageElement(RegisterAccountLocators.TELEPHONE_INPUT)
    password = BasePageElement(RegisterAccountLocators.PASSWORD_INPUT)
    confirm_password = BasePageElement(RegisterAccountLocators.CONFIRM_INPUT)

    address_1 = BasePageElement(RegisterAccountLocators.ADDR_1_INPUT)
    city = BasePageElement(RegisterAccountLocators.ADDR_CITY_INPUT)
    postcode = BasePageElement(RegisterAccountLocators.ADDR_POSTCODE_INPUT)

    def ensure_logged_out(self):
        self.reset_session_via_logout_and_cookies()

    def open_register(self):
        self.ensure_logged_out()
        self.driver.get(self.REGISTER_URL)
        self.wait.until(EC.visibility_of_element_located(RegisterAccountLocators.FIRSTNAME_INPUT))

    def disable_html5_validation(self):
        """Sử dụng execute_script (Tuần 8 - W3) tắt kiểm tra HTML5 để kiểm chứng thông báo lỗi Server."""
        self.driver.execute_script(
            "document.querySelectorAll('form').forEach(f => f.setAttribute('novalidate', 'novalidate'));"
        )

    def scroll_to_element(self, locator):
        """Cuộn phần tử vào giữa khung nhìn trình duyệt (Tuần 8 - W3: 8.3 Scroll)."""
        el = self.wait.until(EC.presence_of_element_located(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
        return el

    def capture_element_screenshot(self, locator, filepath):
        """Chụp ảnh riêng vùng phần tử WebElement.screenshot() (Tuần 8 - W3: 8.7 Screenshot)."""
        try:
            el = self.scroll_to_element(locator)
            if el.is_displayed():
                el.screenshot(filepath)
                return True
        except (TimeoutException, NoSuchElementException):
            pass
        return False

    def submit_register_form(
        self,
        firstname="Duy",
        lastname="Nguyen",
        email=None,
        telephone="0912345678",
        password="Test@1234",
        confirm=None,
        agree=True,
        bypass_html5=False,
    ):
        if email is None:
            email = f"n06_auto_{int(time.time() * 1000)}@example.com"
        if confirm is None:
            confirm = password

        if bypass_html5:
            self.disable_html5_validation()

        # Gán dữ liệu thông qua BasePageElement descriptors (Mục 6.3)
        self.firstname = firstname
        self.lastname = lastname
        self.email = email
        self.telephone = telephone
        self.password = password
        self.confirm_password = confirm

        # Kiểm tra trạng thái ô đánh dấu is_enabled() & is_selected() (Tuần 6 - W2)
        cb = self.scroll_to_element(RegisterAccountLocators.PRIVACY_AGREE_CB)
        assert cb.is_enabled(), "Checkbox Privacy Policy bị vô hiệu hóa bất thường!"
        if cb.is_selected() != agree:
            cb.click()

        old_content = self.driver.find_element(*CommonNavLocators.CONTENT_CONTAINER)
        btn = self.wait.until(EC.element_to_be_clickable(RegisterAccountLocators.CONTINUE_BTN))
        btn.click()
        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))
        return email

    def open_login(self, logout_first=True):
        self.open_login_page(reset_session=logout_first)

    def login(self, email, password, use_enter=False):
        self.login_with_credentials(email, password, submit_with_enter=use_enter)

    def submit_forgot_password(self, email):
        self.request_password_reset(email)

    def update_profile_info(self, firstname, lastname, telephone):
        self.driver.get(self.EDIT_URL)
        self.wait.until(EC.url_contains("route=account/edit"))
        old_content = self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))
        self.firstname = firstname
        self.lastname = lastname
        self.telephone = telephone
        # Đọc ngược lại get_attribute('value') qua descriptor để xác nhận trước khi lưu (Tuần 6 - W1)
        assert self.telephone == str(telephone)
        self.wait.until(EC.element_to_be_clickable(RegisterAccountLocators.CONTINUE_BTN)).click()
        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))

    def change_password(self, new_password):
        self.driver.get(self.PASSWORD_URL)
        old_content = self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))
        self.password = new_password
        self.confirm_password = new_password
        self.wait.until(EC.element_to_be_clickable(RegisterAccountLocators.CONTINUE_BTN)).click()
        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))

    def try_delete_first_address(self):
        """Thử xóa địa chỉ mặc định và xử lý hộp thoại JS Alert nếu bật lên (Tuần 7 - W3: 7.3 Alerts)."""
        self.driver.get(self.ADDRESS_LIST_URL)
        old_content = self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))
        btns = self.wait.until(EC.presence_of_all_elements_located(RegisterAccountLocators.DELETE_ADDR_BTNS))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btns[0])
        btns[0].click()
        try:
            alert = WebDriverWait(self.driver, 3).until(EC.alert_is_present())
            alert.accept()
        except (TimeoutException, WebDriverException):
            pass
        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))

    def add_new_address(
        self,
        firstname="Tung Anh",
        lastname="Nguyen",
        address1="12 Chua Boc",
        city="Ha Noi",
        postcode="100000",
        country_text="Viet Nam",
        zone_text="Ha Noi",
        set_default=True,
    ):
        """
        Thêm địa chỉ mới sử dụng `Select` (`select_by_visible_text`, `first_selected_option`) của Tuần 6 - W2
        và điều kiện chờ tự viết `ZoneOptionsLoaded` (`__call__`) của Tuần 7 - W2.
        """
        self.driver.get(self.ADDRESS_ADD_URL)
        self.firstname = firstname
        self.lastname = lastname
        self.address_1 = address1
        self.city = city
        self.postcode = postcode

        country_el = self.scroll_to_element(RegisterAccountLocators.ADDR_COUNTRY_SELECT)
        country_select = Select(country_el)
        country_select.select_by_visible_text(country_text)
        assert country_text in country_select.first_selected_option.text

        # Áp dụng Custom Wait (__call__) chờ AJAX tải danh sách Tỉnh/Thành hoàn tất (Tuần 7 - W2)
        matched_zone_text = self.wait.until(
            ZoneOptionsLoaded(RegisterAccountLocators.ADDR_ZONE_SELECT, zone_text)
        )
        zone_select = Select(self.driver.find_element(*RegisterAccountLocators.ADDR_ZONE_SELECT))
        zone_select.select_by_visible_text(matched_zone_text)

        if set_default:
            radio = self.driver.find_element(*RegisterAccountLocators.DEFAULT_ADDR_YES_RADIO)
            if not radio.is_selected():
                radio.click()

        old_content = self.driver.find_element(*CommonNavLocators.CONTENT_CONTAINER)
        self.scroll_to_element(RegisterAccountLocators.CONTINUE_BTN).click()
        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))

    def get_h1_text(self):
        for _ in range(3):
            try:
                els = self.driver.find_elements(*CommonNavLocators.PAGE_HEADING_H1)
                return els[0].text.strip() if els else ""
            except StaleElementReferenceException:
                continue
        return ""

    def is_account_created(self):
        return "route=account/success" in self.driver.current_url or "Your Account Has Been Created!" in self.get_h1_text()

    def is_logged_in_dashboard(self):
        return self.is_at_my_account_dashboard()

    def get_all_field_errors(self):
        return " | ".join(
            e.text.strip() for e in self.driver.find_elements(*CommonNavLocators.FIELD_DANGER_TEXTS) if e.text.strip()
        )

    def get_alert_danger_text(self):
        return self.get_danger_banner_text()

    def get_alert_success_text(self):
        return self.get_success_banner_text()


class CustomerPage(AccountPage):
    """Luồng kiểm thử Cụm 2. Giữ API AccountPage cũ cho các cụm dùng chung."""

    from .cum2_cum3_locators import CustomerLocators as loc

    def route(self):
        from urllib.parse import urlparse, parse_qs
        return parse_qs(urlparse(self.driver.current_url).query).get("route", [""])[0]

    def require_page(self, route):
        assert self.route() == "account/" + route, (
            f"Cần account/{route}, nhận {self.route()}: {self.get_h1_text()} "
            f"{self.get_alert_danger_text()} {self.get_all_field_errors()}"
        )

    def follow(self, label):
        self.click(self.loc.content_link(label))

    def sign_out(self):
        self.click(self.loc.LOGOUT)
        self.require_page("logout")

    def register(self, email, password, phone="0912345678", last="Nguyen",
                 confirm=None, agree=True, native_error=False):
        self.open_url()
        self.click(self.loc.MENU)
        self.click(self.loc.REGISTER)
        self.require_page("register")
        self.firstname, self.lastname = "Minh", last
        self.email, self.telephone = email, phone
        self.password = password
        self.confirm_password = password if confirm is None else confirm
        assert len(self.password) == len(password), "Độ dài Password thực nhập khác dữ liệu"
        assert self.telephone == phone
        no = self.find_clickable(self.loc.NEWS_NO)
        if not no.is_selected():
            no.click()
        policy = self.find_clickable(RegisterAccountLocators.PRIVACY_AGREE_CB)
        if policy.is_selected() != agree:
            policy.click()
        assert policy.is_selected() == agree and no.is_selected()
        if native_error:
            self.click(self.loc.SUBMIT)
        else:
            self.submit_form()

    def submit_form(self):
        before = self.find_visible(CommonNavLocators.CONTENT_CONTAINER)
        self.click(self.loc.SUBMIT)
        self.wait.until(EC.staleness_of(before), "Biểu mẫu chưa chuyển trang")
        self.find_visible(CommonNavLocators.CONTENT_CONTAINER)

    def dashboard(self):
        self.require_page("account")
        assert "My Account" in [x.text for x in self.driver.find_elements(
            *CommonNavLocators.PAGE_HEADING_H2)]
        for label in ("Edit your account information", "Change your password"):
            self.find_visible(self.loc.content_link(label))

    def profile(self):
        self.driver.get(self.EDIT_URL)
        self.require_page("edit")
        return self.firstname, self.lastname, self.email, self.telephone

    def expect_error(self, message, field=None):
        locator = self.loc.field_error(field) if field else CommonNavLocators.ALERT_DANGER
        text = self.find_visible(locator).text
        assert message in text, text
        assert not self.get_alert_success_text()

    def expect_success(self, message):
        text = self.find_visible(CommonNavLocators.ALERT_SUCCESS).text
        assert message in text, text

    def book(self):
        self.driver.get(self.ADDRESS_LIST_URL)
        self.require_page("address")

    def addresses(self):
        return [row.text for row in self.driver.find_elements(*self.loc.ADDRESS_ROWS)]

    def address_action(self, street, action):
        from selenium.webdriver.common.by import By
        rows = [row for row in self.driver.find_elements(*self.loc.ADDRESS_ROWS)
                if street in row.text.splitlines()]
        assert len(rows) == 1, f"Không xác định được dòng {street}: {self.addresses()}"
        rows[0].find_element(By.LINK_TEXT, action).click()
        if action == "Delete":
            try:
                WebDriverWait(self.driver, 1).until(EC.alert_is_present()).accept()
            except TimeoutException:
                pass
        self.find_visible(CommonNavLocators.CONTENT_CONTAINER)

    def new_address(self, street, default):
        self.follow("New Address")
        self.firstname, self.lastname = "Minh", "Nguyen"
        self.address_1, self.city, self.postcode = street, "Ha Noi", "100000"
        Select(self.find_visible(RegisterAccountLocators.ADDR_COUNTRY_SELECT)).select_by_visible_text("Viet Nam")
        zone = RegisterAccountLocators.ADDR_ZONE_SELECT
        self.wait.until(ZoneOptionsLoaded(zone, "Ha Noi"))
        Select(self.find_visible(zone)).select_by_visible_text("Ha Noi")
        radio = self.find_clickable(RegisterAccountLocators.DEFAULT_ADDR_YES_RADIO
                                    if default else self.loc.DEFAULT_NO)
        if not radio.is_selected():
            radio.click()
        assert radio.is_selected()
        self.submit_form()
        self.expect_success("Your address has been successfully added")

    def is_default(self, street):
        self.address_action(street, "Edit")
        assert self.address_1 == street
        result = self.find_visible(RegisterAccountLocators.DEFAULT_ADDR_YES_RADIO).is_selected()
        self.book()
        return result
