# -*- coding: utf-8 -*-
"""
LoginPage tách riêng theo đúng yêu cầu Tuần 11 (`locators.py, BasePage, LoginPage, <Trang>Page`).
Áp dụng các kỹ thuật đã học:
- Tuần 6 (W1): Phím đặc biệt `Keys.TAB`, `Keys.ENTER`, `clear()`, `send_keys()`, `get_attribute()`.
- Tuần 7 (W1, W4): `WebDriverWait`, `EC.visibility_of_element_located`, `EC.url_contains`, `current_url`.
- Tuần 8 (W4): Quản lý phiên bằng Cookie (`get_cookies`, `get_cookie`, `delete_all_cookies`, `refresh`, `back`).
- Tuần 11 (6.3, 6.4): Dùng `BasePageElement` và `LoginPageLocators`.
"""
from selenium.common.exceptions import WebDriverException, TimeoutException, StaleElementReferenceException
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

try:
    from .base_page import BasePage
except ImportError:
    from pages.base_page import BasePage

from .cum2_cum3_locators import LoginPageLocators, CommonNavLocators
from .elements import BasePageElement


class LoginPage(BasePage):
    BASE_URL = "https://tutorialsninja.com/demo/"
    LOGIN_URL = BASE_URL + "index.php?route=account/login"
    LOGOUT_URL = BASE_URL + "index.php?route=account/logout"
    FORGOT_URL = BASE_URL + "index.php?route=account/forgotten"

    # Khai báo Page Elements theo mục 6.3 tài liệu selenium-python (Tuần 11)
    email_input = BasePageElement(LoginPageLocators.EMAIL_INPUT)
    password_input = BasePageElement(LoginPageLocators.PASSWORD_INPUT)

    def __init__(self, driver):
        super().__init__(driver)
        self.wait = WebDriverWait(driver, 12)

    def reset_session_via_logout_and_cookies(self):
        """
        Đảm bảo đăng xuất sạch trước ca kiểm thử mới; kiểm tra API Cookie của Tuần 8 (W4).
        Lưu ý: Chỉ gọi logout route thay vì xóa trắng cookie khi đang test dở giỏ hàng,
        còn với trang Login độc lập có thể kiểm tra `get_cookies()`.
        """
        self.driver.get(self.LOGOUT_URL)
        self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))

    def get_session_cookie_names(self):
        """Đọc danh sách tên cookie phiên hiện tại (Tuần 8 - W4: get_cookies)."""
        return [c.get("name", "") for c in self.driver.get_cookies()]

    def clear_all_browser_cookies(self):
        """Xóa toàn bộ cookie phiên trình duyệt và tải lại trang (Tuần 8 - W4: delete_all_cookies, refresh)."""
        self.driver.delete_all_cookies()
        self.driver.refresh()
        self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))

    def open_login_page(self, reset_session=True):
        if reset_session:
            self.reset_session_via_logout_and_cookies()
        self.driver.get(self.LOGIN_URL)
        self.wait.until(EC.visibility_of_element_located(LoginPageLocators.EMAIL_INPUT))

    def login_with_credentials(self, email, password, submit_with_enter=False):
        """
        Điền thông tin đăng nhập; hỗ trợ di chuyển bằng `Keys.TAB` và gửi bằng `Keys.ENTER`
        theo đúng chuyên đề Nhập liệu & Phím đặc biệt (Tuần 6 - W1).
        """
        self.email_input = email
        email_el = self.driver.find_element(*LoginPageLocators.EMAIL_INPUT)

        old_content = self.driver.find_element(*CommonNavLocators.CONTENT_CONTAINER)
        if submit_with_enter:
            # Dùng Keys.TAB chuyển tiêu điểm từ ô Email sang ô Password rồi gõ phím & nhấn Keys.ENTER
            email_el.send_keys(Keys.TAB)
            pw_el = self.wait.until(EC.visibility_of_element_located(LoginPageLocators.PASSWORD_INPUT))
            pw_el.clear()
            if password:
                pw_el.send_keys(password)
            pw_el.send_keys(Keys.ENTER)
        else:
            self.password_input = password
            btn = self.wait.until(EC.element_to_be_clickable(LoginPageLocators.LOGIN_SUBMIT_BTN))
            btn.click()

        # Áp dụng EC.staleness_of (Tuần 7 - W4) chờ trang cũ hủy hoàn toàn trước khi đọc DOM mới
        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))

    def request_password_reset(self, email):
        """Mở liên kết Forgotten Password bằng By.LINK_TEXT (Tuần 6 - W3) và gửi yêu cầu."""
        self.open_login_page(reset_session=False)
        link = self.wait.until(EC.element_to_be_clickable(LoginPageLocators.FORGOTTEN_PASS_LINK))
        link.click()
        self.wait.until(EC.url_contains("route=account/forgotten"))
        old_content = self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))
        self.email_input = email
        self.wait.until(EC.element_to_be_clickable(LoginPageLocators.CONTINUE_BTN)).click()
        try:
            WebDriverWait(self.driver, 6).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))

    def is_at_my_account_dashboard(self):
        if "route=account/account" in self.driver.current_url:
            return True
        for _ in range(3):
            try:
                headings = [h.text.strip() for h in self.driver.find_elements(*CommonNavLocators.PAGE_HEADING_H2)]
                return "route=account/account" in self.driver.current_url or "My Account" in headings
            except StaleElementReferenceException:
                continue
        return "route=account/account" in self.driver.current_url

    def get_danger_banner_text(self):
        els = self.driver.find_elements(*CommonNavLocators.ALERT_DANGER)
        return " | ".join(e.text.strip() for e in els if e.text.strip())

    def get_success_banner_text(self):
        els = self.driver.find_elements(*CommonNavLocators.ALERT_SUCCESS)
        return " | ".join(e.text.strip() for e in els if e.text.strip())
