# -*- coding: utf-8 -*-
"""
Áp dụng chuẩn kiến thức bài giảng Tuần 7 & Tuần 11:
1. BasePageElement (Mục 6.3 Page elements - selenium-python.readthedocs.io):
   Sử dụng Python Descriptor (__set__, __get__) để đọc/ghi ô input gọn và chuẩn POM.
2. Điều kiện chờ tự viết bằng phương thức __call__ (Tuần 7 - W2: Điều khiển động):
   Chờ AJAX nạp xong danh sách Tỉnh/Thành (Zone) hoặc thông báo AJAX Review xuất hiện.
"""
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC


class BasePageElement:
    """
    Descriptor đại diện cho 1 ô nhập liệu trên trang (Mục 6.3 tài liệu selenium-python).
    Khi gán `page.email_text = 'abc'`, tự động chờ phần tử hiển thị, clear() và send_keys().
    Khi đọc `val = page.email_text`, trả về get_attribute('value') (Tuần 6 - W1).
    """
    def __init__(self, locator):
        self.locator = locator

    def __set__(self, obj, value):
        driver = obj.driver
        el = WebDriverWait(driver, 12).until(EC.visibility_of_element_located(self.locator))
        el.clear()
        if value is not None and str(value) != "":
            el.send_keys(str(value))

    def __get__(self, obj, owner):
        driver = obj.driver
        el = WebDriverWait(driver, 12).until(EC.presence_of_element_located(self.locator))
        return el.get_attribute("value")


class ZoneOptionsLoaded:
    """
    Điều kiện chờ tự viết cài đặt __call__ (Tuần 7 - W2) cho WebDriverWait.until():
    Chờ đến khi dropdown Region / State nạp xong dữ liệu AJAX và có chứa tỉnh/thành cần chọn.
    Bọc StaleElementReferenceException khi AJAX đang thay thế thẻ <option> giữa chừng.
    """
    def __init__(self, select_locator, target_zone_text):
        self.select_locator = select_locator
        self.target_zone_text = target_zone_text.lower()

    def __call__(self, driver):
        from selenium.common.exceptions import StaleElementReferenceException, NoSuchElementException, WebDriverException
        try:
            el = driver.find_element(*self.select_locator)
            if not el.is_enabled():
                return False
            options = Select(el).options
            if len(options) <= 1:
                return False
            for opt in options:
                txt = opt.text
                if self.target_zone_text in txt.lower():
                    return txt
            return False
        except (StaleElementReferenceException, NoSuchElementException, WebDriverException):
            return False


class AjaxAlertAppeared:
    """
    Điều kiện chờ tự viết cài đặt __call__ (Tuần 7 - W2):
    Chờ thông báo kết quả AJAX mới xuất hiện bên trong form đánh giá sản phẩm (#form-review).
    """
    def __init__(self, alert_locator):
        self.alert_locator = alert_locator

    def __call__(self, driver):
        alerts = driver.find_elements(*self.alert_locator)
        for alert in alerts:
            if alert.is_displayed() and alert.text.strip():
                return alert
        return False


class CartHeaderTextChanged:
    """
    Điều kiện chờ tự viết cài đặt __call__ (Tuần 7 - W2) cho Cụm 1:
    Chờ nhãn nút Cart đen trên Header cập nhật chuỗi mới sau thao tác AJAX Add/Remove.
    """
    def __init__(self, cart_total_locator, expected_substring):
        self.cart_total_locator = cart_total_locator
        self.expected_substring = expected_substring

    def __call__(self, driver):
        els = driver.find_elements(*self.cart_total_locator)
        for el in els:
            txt = el.text.strip()
            if self.expected_substring in txt:
                return txt
        return False


class AccordionStepExpanded:
    """
    Điều kiện chờ tự viết cài đặt __call__ (Tuần 7 - W2) cho Cụm 4 (Checkout 6 bước Accordion):
    Chờ panel bước tiếp theo mở ra hoàn toàn (có class 'in' hoặc phần tử con hiển thị tương tác được).
    """
    def __init__(self, panel_locator):
        self.panel_locator = panel_locator

    def __call__(self, driver):
        els = driver.find_elements(*self.panel_locator)
        for el in els:
            cls = el.get_attribute("class") or ""
            if el.is_displayed() and ("in" in cls.split() or el.size.get("height", 0) > 20):
                return el
        return False


class TrackingValuePopulated:
    """
    Điều kiện chờ tự viết cài đặt __call__ (Tuần 7 - W2) cho Cụm 5 (Affiliate Tracking Generator):
    Chờ ô textarea Tracking Link tự động sinh ra URL chứa 'tracking=' sau khi chọn sản phẩm gợi ý.
    """
    def __init__(self, textarea_locator, expected_token="tracking="):
        self.textarea_locator = textarea_locator
        self.expected_token = expected_token

    def __call__(self, driver):
        els = driver.find_elements(*self.textarea_locator)
        for el in els:
            val = el.get_attribute("value") or ""
            if self.expected_token in val:
                return val
        return False
