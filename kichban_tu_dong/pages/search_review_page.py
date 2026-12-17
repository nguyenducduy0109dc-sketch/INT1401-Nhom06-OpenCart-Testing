# -*- coding: utf-8 -*-
"""
SearchReviewPage phụ trách Cụm 3: Tìm kiếm, Danh mục, Sắp xếp, Chi tiết SP, So sánh & Review.
Tích hợp trực tiếp các kỹ thuật thực hành Tuần 6 -> Tuần 11:
- Tuần 6 (W1, W2, W3): `Keys.ENTER`, `Select` (`select_by_visible_text`, `select_by_value`, `first_selected_option`),
  `is_selected()`, `is_enabled()`, `By.TAG_NAME`, `By.XPATH`, `By.LINK_TEXT`, `By.PARTIAL_LINK_TEXT`.
- Tuần 7 (W2, W4): Điều kiện chờ tự viết `AjaxAlertAppeared` (`__call__`), `EC.staleness_of`, `EC.url_contains`.
- Tuần 8 (W1, W3) & Tuần 10 (W1): `ActionChains(driver).move_to_element(...).perform()` mở Menu nhiều cấp trên Navbar,
  cuộn trang `execute_script` và chụp ảnh phần tử `element.screenshot()`.
- Tuần 9 (W1, W4): Duyệt bảng `<table>` bằng `By.TAG_NAME` (`tr`, `td`) + `sorted()`, và kiểm tra ảnh không bị hỏng
  bằng `execute_script("return arguments[0].naturalWidth > 0", img)`.
"""
import re
from selenium.common.exceptions import WebDriverException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

try:
    from .base_page import BasePage
except ImportError:
    from pages.base_page import BasePage

from .cum2_cum3_locators import (
    CommonNavLocators,
    SearchCatalogLocators,
    ProductReviewLocators,
)
from .elements import BasePageElement, AjaxAlertAppeared


class SearchReviewPage(BasePage):
    BASE_URL = "https://tutorialsninja.com/demo/"
    SEARCH_PAGE_URL = BASE_URL + "index.php?route=product/search"
    COMPARE_PAGE_URL = BASE_URL + "index.php?route=product/compare"
    DESKTOPS_CAT_URL = BASE_URL + "index.php?route=product/category&path=20"
    LAPTOPS_CAT_URL = BASE_URL + "index.php?route=product/category&path=18"

    # Page Elements theo chuẩn mục 6.3 (Tuần 11)
    header_search_box = BasePageElement(SearchCatalogLocators.HEADER_SEARCH_INPUT)
    criteria_box = BasePageElement(SearchCatalogLocators.CRITERIA_INPUT)
    reviewer_name_box = BasePageElement(ProductReviewLocators.REVIEW_NAME_INPUT)

    def __init__(self, driver):
        super().__init__(driver)
        self.wait = WebDriverWait(driver, 12)

    def ensure_usd(self):
        """Đồng bộ đơn vị tiền tệ về USD ($) trên Header."""
        self.driver.get(self.BASE_URL)
        try:
            curr_btn = self.wait.until(EC.element_to_be_clickable(CommonNavLocators.CURRENCY_TOGGLE))
            if "$" not in curr_btn.text:
                curr_btn.click()
                usd_btn = self.wait.until(EC.element_to_be_clickable(CommonNavLocators.CURRENCY_USD_BTN))
                usd_btn.click()
                self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))
        except Exception:
            pass

    def search_from_header(self, keyword, use_enter_key=False):
        """
        Tìm kiếm từ thanh Header; hỗ trợ gửi bằng `Keys.ENTER` (Tuần 6 - W1) hoặc nút bấm,
        đồng thời dùng `EC.staleness_of` (Tuần 7 - W4) đảm bảo trang cũ đã chuyển xong.
        """
        self.driver.get(self.BASE_URL)
        old_content = self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))
        self.header_search_box = keyword

        if use_enter_key:
            inp = self.driver.find_element(*SearchCatalogLocators.HEADER_SEARCH_INPUT)
            inp.send_keys(Keys.ENTER)
        else:
            self.wait.until(EC.element_to_be_clickable(SearchCatalogLocators.HEADER_SEARCH_BTN)).click()

        try:
            WebDriverWait(self.driver, 5).until(EC.staleness_of(old_content))
        except (TimeoutException, WebDriverException):
            pass
        self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))

    def search_advanced(self, keyword, category_value=None, sub_category=False, in_description=False):
        """
        Tìm kiếm nâng cao sử dụng `Select.select_by_value` và kiểm tra `is_enabled()`, `is_selected()`
        của ô đánh dấu (Tuần 6 - W2: Danh sách chọn & ô đánh dấu).
        """
        self.driver.get(self.SEARCH_PAGE_URL)
        self.wait.until(EC.url_contains("route=product/search"))
        self.criteria_box = keyword

        if category_value is not None:
            cat_el = self.wait.until(EC.visibility_of_element_located(SearchCatalogLocators.CATEGORY_SELECT))
            Select(cat_el).select_by_value(str(category_value))

        sub_cb = self.driver.find_element(*SearchCatalogLocators.SUB_CATEGORY_CB)
        if sub_cb.is_enabled() and sub_cb.is_selected() != sub_category:
            sub_cb.click()

        desc_cb = self.driver.find_element(*SearchCatalogLocators.DESCRIPTION_CB)
        if desc_cb.is_enabled() and desc_cb.is_selected() != in_description:
            desc_cb.click()

        self.wait.until(EC.element_to_be_clickable(SearchCatalogLocators.SEARCH_BTN)).click()
        self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))

    def open_category_via_hover_menu(self, parent_menu_locator, show_all_locator, fallback_url):
        """
        Mở danh mục sản phẩm bằng cách di chuột qua Menu nhiều cấp trên Navbar
        sử dụng `ActionChains(driver).move_to_element(...).perform()` (Tuần 8 W1 & Tuần 10 W1).
        """
        self.driver.get(self.BASE_URL)
        try:
            parent_el = self.wait.until(EC.visibility_of_element_located(parent_menu_locator))
            ActionChains(self.driver).move_to_element(parent_el).perform()
            sub_el = WebDriverWait(self.driver, 4).until(EC.element_to_be_clickable(show_all_locator))
            sub_el.click()
            self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))
        except Exception:
            # Dự phòng nếu màn hình thu nhỏ ở chế độ mobile hamburger
            self.driver.get(fallback_url)
            self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))

    def sort_current_category(self, sort_visible_text):
        """Sắp xếp danh sách bằng `Select.select_by_visible_text` & kiểm tra `first_selected_option` (Tuần 6 - W2)."""
        sel_el = self.wait.until(EC.visibility_of_element_located(SearchCatalogLocators.SORT_SELECT))
        select_obj = Select(sel_el)
        select_obj.select_by_visible_text(sort_visible_text)
        self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))
        current_sel = Select(self.wait.until(EC.visibility_of_element_located(SearchCatalogLocators.SORT_SELECT)))
        assert sort_visible_text in current_sel.first_selected_option.text

    def open_category_and_sort(self, category_url, sort_visible_text):
        if "path=20" in category_url:
            self.open_category_via_hover_menu(
                CommonNavLocators.NAV_DESKTOPS_MENU,
                CommonNavLocators.NAV_SHOW_ALL_DESKTOPS,
                category_url,
            )
        elif "path=18" in category_url:
            self.open_category_via_hover_menu(
                CommonNavLocators.NAV_LAPTOPS_MENU,
                CommonNavLocators.NAV_SHOW_ALL_LAPTOPS,
                category_url,
            )
        else:
            self.driver.get(category_url)
        self.sort_current_category(sort_visible_text)

    def get_result_titles(self):
        return [el.text.strip() for el in self.driver.find_elements(*SearchCatalogLocators.PRODUCT_TITLE_LINKS)]

    def get_content_text(self):
        return self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER)).text

    def get_displayed_main_prices(self):
        prices = []
        for p_el in self.driver.find_elements(*SearchCatalogLocators.PRODUCT_PRICE_PARAS):
            new_els = p_el.find_elements(By.CSS_SELECTOR, "span.price-new")
            raw_line = new_els[0].text if new_els else p_el.text.split("\n")[0]
            nums = re.findall(r"[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?", raw_line)
            if nums:
                prices.append(float(nums[0].replace(",", "")))
        return prices

    def open_product_detail(self, product_id):
        self.driver.get(f"{self.BASE_URL}index.php?route=product/product&product_id={product_id}")
        self.wait.until(EC.visibility_of_element_located(CommonNavLocators.PAGE_HEADING_H1))

    def verify_product_images_not_broken(self):
        """
        Kiểm tra toàn bộ thẻ `<img>` của sản phẩm đã tải thật (`naturalWidth > 0`)
        theo đúng bài thực hành Ảnh hỏng (Broken Images - Tuần 9 W4).
        """
        imgs = self.wait.until(EC.presence_of_all_elements_located(ProductReviewLocators.PRODUCT_IMAGES))
        loaded_flags = [
            bool(self.driver.execute_script("return arguments[0].complete && arguments[0].naturalWidth > 0;", img))
            for img in imgs
        ]
        return len(imgs) > 0 and all(loaded_flags)

    def add_product_to_compare(self, product_id):
        self.open_product_detail(product_id)
        btn = self.wait.until(EC.element_to_be_clickable(ProductReviewLocators.COMPARE_THIS_PRODUCT_BTN))
        ActionChains(self.driver).move_to_element(btn).click().perform()
        self.wait.until(EC.visibility_of_element_located(CommonNavLocators.ALERT_SUCCESS))

    def clear_comparison_table(self):
        self.driver.get(self.COMPARE_PAGE_URL)
        for _ in range(6):
            rm_btns = self.driver.find_elements(*SearchCatalogLocators.REMOVE_COMPARE_LINK)
            if not rm_btns:
                break
            rm_btns[0].click()
            self.wait.until(EC.presence_of_element_located(CommonNavLocators.CONTENT_CONTAINER))

    def get_compared_product_names(self):
        """
        Đọc dữ liệu bảng So sánh bằng `By.TAG_NAME` ('tr', 'td', 'strong')
        theo đúng chuyên đề Bảng dữ liệu (Tables - Tuần 9 W1) và chụp ảnh bảng bằng `element.screenshot()`.
        """
        self.driver.get(self.COMPARE_PAGE_URL)
        tables = self.driver.find_elements(*SearchCatalogLocators.COMPARE_TABLE)
        if not tables:
            return []
        rows = tables[0].find_elements(By.TAG_NAME, "tr")
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if cells and cells[0].text.strip() == "Product":
                names = []
                for cell in cells[1:]:
                    strongs = cell.find_elements(By.TAG_NAME, "strong")
                    names.append(strongs[0].text.strip() if strongs else cell.text.strip())
                return [n for n in names if n]
        return []

    def capture_compare_table_screenshot(self, filepath):
        """Chụp ảnh riêng bảng so sánh sản phẩm bằng `WebElement.screenshot()` (Tuần 8 - W3)."""
        tables = self.driver.find_elements(*SearchCatalogLocators.COMPARE_TABLE)
        if tables and tables[0].is_displayed():
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", tables[0])
            tables[0].screenshot(filepath)

    def submit_review(self, product_id, reviewer_name, review_text, rating=5):
        """
        Gửi đánh giá sản phẩm kết hợp cuộn trang `execute_script` (Tuần 8 - W3)
        và điều kiện chờ tự viết `AjaxAlertAppeared` (`__call__` - Tuần 7 W2).
        """
        self.open_product_detail(product_id)
        tab = self.wait.until(EC.element_to_be_clickable(ProductReviewLocators.REVIEWS_TAB_LINK))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", tab)
        tab.click()

        name_el = self.wait.until(EC.visibility_of_element_located(ProductReviewLocators.REVIEW_NAME_INPUT))
        name_el.clear()
        if reviewer_name:
            if len(reviewer_name) > 50:
                self.driver.execute_script("arguments[0].value = arguments[1];", name_el, reviewer_name)
            else:
                self.reviewer_name_box = reviewer_name

        rev_el = self.wait.until(EC.visibility_of_element_located(ProductReviewLocators.REVIEW_TEXT_AREA))
        rev_el.clear()
        if review_text:
            if len(review_text) > 100:
                self.driver.execute_script("arguments[0].value = arguments[1];", rev_el, review_text)
            else:
                rev_el.send_keys(review_text)

        if rating is not None:
            radio = self.driver.find_element(By.XPATH, f"//input[@name='rating' and @value='{int(rating)}']")
            radio.click()
            assert radio.is_selected()

        # Dọn thông báo cũ trước khi bấm gửi để Custom Wait (__call__) bắt đúng thông báo AJAX mới
        self.driver.execute_script(
            "document.querySelectorAll('#form-review div.alert').forEach(e => e.remove());"
        )
        submit_btn = self.wait.until(EC.element_to_be_clickable(ProductReviewLocators.REVIEW_SUBMIT_BTN))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_btn)
        submit_btn.click()

        alert_el = self.wait.until(AjaxAlertAppeared(ProductReviewLocators.REVIEW_FORM_ALERTS))
        return alert_el.get_attribute("class"), alert_el.text.strip()
