# -*- coding: utf-8 -*-
"""
Bộ lớp định vị phần tử (Locators) cho Cụm 2 & Cụm 3 theo chuẩn mục 6.4 tài liệu
selenium-python.readthedocs.io (Tuần 11) kết hợp đa dạng hóa chiến lược định vị (Tuần 6 - W3):
By.ID, By.NAME, By.XPATH, By.LINK_TEXT, By.PARTIAL_LINK_TEXT, By.TAG_NAME, By.CLASS_NAME, By.CSS_SELECTOR.
"""
from selenium.webdriver.common.by import By


class CommonNavLocators:
    """Định vị thanh điều hướng chung, tiền tệ và menu nhiều cấp (Tuần 8 W1 & Tuần 10 W1)."""
    CONTENT_CONTAINER = (By.ID, "content")
    PAGE_HEADING_H1 = (By.XPATH, "//div[@id='content']//h1")
    PAGE_HEADING_H2 = (By.XPATH, "//div[@id='content']//h2")
    ALERT_DANGER = (By.CSS_SELECTOR, "div.alert.alert-danger, div.alert.alert-warning")
    ALERT_SUCCESS = (By.CSS_SELECTOR, "div.alert.alert-success")
    FIELD_DANGER_TEXTS = (By.CLASS_NAME, "text-danger")

    # Menu nhiều cấp trên thanh Navbar để tập dùng ActionChains.move_to_element (T10-W1)
    NAV_DESKTOPS_MENU = (By.LINK_TEXT, "Desktops")
    NAV_SHOW_ALL_DESKTOPS = (By.PARTIAL_LINK_TEXT, "Show All Desktops")
    NAV_LAPTOPS_MENU = (By.LINK_TEXT, "Laptops & Notebooks")
    NAV_SHOW_ALL_LAPTOPS = (By.PARTIAL_LINK_TEXT, "Show All Laptops")

    # Tiền tệ Header
    CURRENCY_TOGGLE = (By.CSS_SELECTOR, "#form-currency button.dropdown-toggle")
    CURRENCY_USD_BTN = (By.NAME, "USD")


class LoginPageLocators:
    """Định vị trang Đăng nhập & Quên mật khẩu (Tuần 11: LoginPage)."""
    EMAIL_INPUT = (By.ID, "input-email")
    PASSWORD_INPUT = (By.ID, "input-password")
    LOGIN_SUBMIT_BTN = (By.XPATH, "//input[@type='submit' and @value='Login']")
    FORGOTTEN_PASS_LINK = (By.LINK_TEXT, "Forgotten Password")
    CONTINUE_BTN = (By.XPATH, "//input[@type='submit' and @value='Continue']")
    LOGOUT_SIDEBAR_LINK = (By.LINK_TEXT, "Logout")


class RegisterAccountLocators:
    """Định vị trang Đăng ký, Sửa thông tin tài khoản & Sổ địa chỉ (Cụm 2)."""
    FIRSTNAME_INPUT = (By.ID, "input-firstname")
    LASTNAME_INPUT = (By.ID, "input-lastname")
    EMAIL_INPUT = (By.ID, "input-email")
    TELEPHONE_INPUT = (By.ID, "input-telephone")
    PASSWORD_INPUT = (By.ID, "input-password")
    CONFIRM_INPUT = (By.ID, "input-confirm")

    PRIVACY_AGREE_CB = (By.NAME, "agree")
    CONTINUE_BTN = (By.CSS_SELECTOR, "input.btn.btn-primary[value='Continue']")

    # Sổ địa chỉ (Address Book - Tuần 6 W2 Select dropdown & Tuần 7 W3 Alert)
    ADDR_1_INPUT = (By.ID, "input-address-1")
    ADDR_CITY_INPUT = (By.ID, "input-city")
    ADDR_POSTCODE_INPUT = (By.ID, "input-postcode")
    ADDR_COUNTRY_SELECT = (By.ID, "input-country")
    ADDR_ZONE_SELECT = (By.ID, "input-zone")
    DEFAULT_ADDR_YES_RADIO = (By.XPATH, "//input[@name='default' and @value='1']")
    DELETE_ADDR_BTNS = (By.CSS_SELECTOR, "a.btn.btn-danger")


class SearchCatalogLocators:
    """Định vị Tìm kiếm, Danh mục, Sắp xếp & Bảng So sánh (Cụm 3 - Tuần 6, 8, 9, 10)."""
    HEADER_SEARCH_INPUT = (By.NAME, "search")
    HEADER_SEARCH_BTN = (By.CSS_SELECTOR, "#search button")

    # Trang Tìm kiếm nâng cao (route=product/search)
    CRITERIA_INPUT = (By.ID, "input-search")
    CATEGORY_SELECT = (By.NAME, "category_id")
    SUB_CATEGORY_CB = (By.NAME, "sub_category")
    DESCRIPTION_CB = (By.ID, "description")
    SEARCH_BTN = (By.ID, "button-search")

    # Danh sách thẻ sản phẩm & Sắp xếp (Tuần 6 W2 Select + Tuần 9 W1 Sortable)
    SORT_SELECT = (By.ID, "input-sort")
    PRODUCT_CARDS = (By.CLASS_NAME, "product-thumb")
    PRODUCT_TITLE_LINKS = (By.XPATH, "//div[contains(@class,'product-thumb')]//h4/a")
    PRODUCT_PRICE_PARAS = (By.CSS_SELECTOR, "div.product-thumb p.price")

    # Bảng So sánh sản phẩm (Tuần 9 W1: By.TAG_NAME table/tr/td)
    COMPARE_TABLE = (By.CSS_SELECTOR, "#content table.table-bordered")
    REMOVE_COMPARE_LINK = (By.LINK_TEXT, "Remove")


class ProductReviewLocators:
    """Định vị Chi tiết sản phẩm, Ảnh (Broken Images T9-W4) & Đánh giá Review (Cụm 3)."""
    PRODUCT_IMAGES = (By.CSS_SELECTOR, "ul.thumbnails img")
    COMPARE_THIS_PRODUCT_BTN = (By.XPATH, "//button[@data-original-title='Compare this Product']")
    REVIEWS_TAB_LINK = (By.PARTIAL_LINK_TEXT, "Reviews")

    REVIEW_NAME_INPUT = (By.ID, "input-name")
    REVIEW_TEXT_AREA = (By.ID, "input-review")
    REVIEW_SUBMIT_BTN = (By.ID, "button-review")
    REVIEW_FORM_ALERTS = (By.CSS_SELECTOR, "#form-review div.alert")


class CustomerLocators:
    """Cụm 2, bản Excel TC-25 đến TC-49."""
    MENU = (By.CSS_SELECTOR, "#top-links .dropdown-toggle")
    REGISTER = (By.CSS_SELECTOR, "#top-links a[href*='account/register']")
    NEWS_NO = (By.CSS_SELECTOR, "input[name='newsletter'][value='0']")
    DEFAULT_NO = (By.CSS_SELECTOR, "input[name='default'][value='0']")
    ADDRESS_ROWS = (By.CSS_SELECTOR, "#content table tbody tr")
    LOGOUT = (By.CSS_SELECTOR, "aside a[href*='account/logout']")
    SUBMIT = (By.CSS_SELECTOR, "#content input[type='submit']")
    FORM_ERRORS = (By.CSS_SELECTOR, "#content .text-danger, .alert-danger, .alert-warning")

    @staticmethod
    def field_error(field):
        return (By.CSS_SELECTOR, f"#input-{field} ~ .text-danger")

    @staticmethod
    def content_link(label):
        return By.XPATH, f"//*[@id='content']//a[normalize-space(.)='{label}']"
