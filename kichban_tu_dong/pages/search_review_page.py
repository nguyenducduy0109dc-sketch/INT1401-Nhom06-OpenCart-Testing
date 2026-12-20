"""Page Object riêng của Cụm 3. Dùng lại bộ định vị chung ở chế độ chỉ đọc."""
import re
from decimal import Decimal

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from .base_page import BasePage
from .cum2_cum3_locators import (
    CommonNavLocators as Nav,
    ProductReviewLocators as Review,
    SearchCatalogLocators as Search,
)
from .elements import BasePageElement, AjaxAlertAppeared


class VerificationPending(RuntimeError):
    """Trang xác minh chưa cho phép truy cập cửa hàng."""


class SearchReviewPage(BasePage):
    header_search_box = BasePageElement(Search.HEADER_SEARCH_INPUT)
    reviewer_name_box = BasePageElement(Review.REVIEW_NAME_INPUT)
    criteria_box = BasePageElement(Search.CRITERIA_INPUT)

    def visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def home(self):
        self.driver.get(self.BASE_URL)
        try:
            self.visible(Search.HEADER_SEARCH_INPUT)
        except TimeoutException as error:
            if "request is being verified" in self.driver.find_element(By.TAG_NAME, "body").text:
                raise VerificationPending("TutorialsNinja chưa hoàn tất xác minh") from error
            raise

    def ensure_usd(self):
        if "$" not in self.visible(Nav.CURRENCY_TOGGLE).text:
            self.click(Nav.CURRENCY_TOGGLE)
            self.click(Nav.CURRENCY_USD_BTN)
        self.wait.until(EC.text_to_be_present_in_element(Nav.CURRENCY_TOGGLE, "$"))

    def search_from_header(self, keyword, enter=False):
        old = self.visible(Nav.CONTENT_CONTAINER)
        self.header_search_box = keyword
        assert self.header_search_box == keyword
        if enter:
            self.visible(Search.HEADER_SEARCH_INPUT).send_keys(Keys.ENTER)
        else:
            self.click(Search.HEADER_SEARCH_BTN)
        self.wait.until(EC.staleness_of(old))
        self.visible(Search.CRITERIA_INPUT)

    def advanced(self, keyword, category="All Categories", sub=False, description=False):
        old = self.visible(Search.CRITERIA_INPUT)
        self.criteria_box = keyword
        Select(self.visible(Search.CATEGORY_SELECT)).select_by_visible_text(category)
        flags = [(Search.SUB_CATEGORY_CB, sub), (Search.DESCRIPTION_CB, description)]
        for locator, target in flags:
            box = self.visible(locator)
            if box.is_selected() != target:
                assert box.is_enabled()
                box.click()
        self.click(Search.SEARCH_BTN)
        self.wait.until(EC.staleness_of(old))
        assert self.criteria_box == keyword
        assert Select(self.visible(Search.CATEGORY_SELECT)).first_selected_option.text.strip() == category
        for locator, target in flags:
            assert self.visible(locator).is_selected() == target

    def titles(self):
        return [a.text.strip() for a in self.driver.find_elements(*Search.PRODUCT_TITLE_LINKS)]

    def no_results(self):
        assert self.titles() == []
        assert "There is no product that matches the search criteria." in self.visible(Nav.CONTENT_CONTAINER).text

    def category(self, laptops=False):
        menu = self.visible(Nav.NAV_LAPTOPS_MENU if laptops else Nav.NAV_DESKTOPS_MENU)
        ActionChains(self.driver).move_to_element(menu).perform()
        # Tìm trong đúng menu vì nhãn Show All có thể dính liền tên danh mục.
        child = menu.find_element(By.XPATH, "../div/a[@class='see-all']")
        assert child.get_attribute("href") == menu.get_attribute("href")
        self.wait.until(EC.element_to_be_clickable(child)).click()
        self.visible(Search.SORT_SELECT)

    def sort(self, option):
        old = self.visible(Search.SORT_SELECT)
        Select(old).select_by_visible_text(option)
        self.wait.until(EC.staleness_of(old))
        assert Select(self.visible(Search.SORT_SELECT)).first_selected_option.text == option

    @staticmethod
    def price(card):
        label = card.find_element(By.CSS_SELECTOR, "p.price")
        discounted = label.find_elements(By.CSS_SELECTOR, ".price-new")
        text = discounted[0].text if discounted else label.text
        match = re.search(r"\$([\d,]+\.\d\d)", text)
        assert match, text
        return Decimal(match[1].replace(",", ""))

    def prices(self):
        return [self.price(c) for c in self.driver.find_elements(*Search.PRODUCT_CARDS)]

    def card(self, name):
        for card in self.driver.find_elements(*Search.PRODUCT_CARDS):
            if card.find_element(By.CSS_SELECTOR, "h4 a").text.strip() == name:
                return card
        raise AssertionError(f"Không có thẻ {name} trong {self.titles()}")

    def open_card(self, name):
        self.card(name).find_element(By.CSS_SELECTOR, "h4 a").click()
        assert self.visible(Nav.PAGE_HEADING_H1).text == name

    def description(self):
        return self.visible((By.ID, "tab-description")).text

    def macbook_details(self, expected_stock):
        card = self.card("MacBook")
        assert self.price(card) == Decimal("602.00")
        tax = card.find_element(By.CSS_SELECTOR, ".price-tax").text.replace(" ", "")
        assert tax == "ExTax:$500.00"
        self.open_card("MacBook")
        content = self.visible(Nav.CONTENT_CONTAINER).text.replace(" ", "")
        for field in ("Brand:Apple", "ProductCode:Product16", "$602.00", tax):
            assert field in content, field
        stock = self.visible((By.XPATH, "//div[@id='content']//li[starts-with(normalize-space(.), 'Availability:')]"))
        actual_stock = stock.text.partition(":")[2].strip()
        assert actual_stock == expected_stock, f"MacBook: expected {expected_stock!r}, got {actual_stock!r}"
        images = self.wait.until(EC.presence_of_all_elements_located(Review.PRODUCT_IMAGES))
        self.wait.until(lambda d: all(d.execute_script(
            "return arguments[0].complete && arguments[0].naturalWidth > 0", img
        ) for img in images))

    def compare_count(self):
        text = self.visible((By.ID, "compare-total")).text
        return int(re.search(r"\((\d+)\)", text)[1])

    def add_compare(self, name, expected):
        card = self.card(name)
        card.find_element(By.CSS_SELECTOR, "button[onclick*='compare.add']").click()
        self.wait.until(EC.text_to_be_present_in_element(Nav.ALERT_SUCCESS, name))
        self.wait.until(lambda _: self.compare_count() == expected)

    def comparison(self):
        self.click((By.CSS_SELECTOR, ".alert-success a[href*='product/compare']"))
        table = self.visible(Search.COMPARE_TABLE)
        result = {}
        for row in table.find_elements(By.TAG_NAME, "tr"):
            cells = [c.text.strip() for c in row.find_elements(By.TAG_NAME, "td")]
            if len(cells) > 1:
                result[cells[0]] = cells[1:]
        return result

    def start_review(self, name, text, stars):
        self.open_card("MacBook")
        self.click(Review.REVIEWS_TAB_LINK)
        self.reviewer_name_box = name
        self.visible(Review.REVIEW_TEXT_AREA).send_keys(text)
        if stars is not None:
            self.click((By.CSS_SELECTOR, f"input[name='rating'][value='{stars}']"))

    def remove_last(self, locator):
        self.visible(locator).send_keys(Keys.END, Keys.BACKSPACE)

    def submit_review(self, name, text, stars):
        # Đọc lại dữ liệu thực tế trước mỗi lần gửi.
        assert self.reviewer_name_box == name
        assert self.visible(Review.REVIEW_TEXT_AREA).get_attribute("value") == text
        buttons = self.driver.find_elements(By.CSS_SELECTOR, "input[name='rating']")
        assert len(buttons) == 5
        assert [b.get_attribute("value") for b in buttons if b.is_selected()] == (
            [] if stars is None else [str(stars)]
        )
        old = self.driver.find_elements(*Review.REVIEW_FORM_ALERTS)
        self.click(Review.REVIEW_SUBMIT_BTN)
        for alert in old:
            self.wait.until(EC.staleness_of(alert))
        new = self.wait.until(AjaxAlertAppeared(Review.REVIEW_FORM_ALERTS))
        return new.get_attribute("class"), new.text.strip()
