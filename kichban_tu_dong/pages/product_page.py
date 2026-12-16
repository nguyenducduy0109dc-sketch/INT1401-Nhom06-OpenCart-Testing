from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException
from .base_page import BasePage
from .locators import ProductLocators, BaseLocators


class ProductPage(BasePage):
    # Product IDs tren tutorialsninja.com/demo
    HP_LP3065_ID = 47
    IMAC_ID = 41
    MACBOOK_ID = 43

    def open_product(self, product_id):
        self.open_url(f"index.php?route=product/product&product_id={product_id}")
        self.find_visible(ProductLocators.QTY_INPUT)

    def add_to_cart_with_qty(self, qty):
        old_cart = self.get_cart_header_text()
        self.type_text(ProductLocators.QTY_INPUT, qty)
        self.click(ProductLocators.ADD_TO_CART_BTN)

        # Doi AJAX Add to Cart hoan tat (nut Add to Cart het trang thai Loading...)
        self.wait.until(
            lambda d: d.find_element(*ProductLocators.ADD_TO_CART_BTN).is_enabled()
            and "Loading" not in d.find_element(*ProductLocators.ADD_TO_CART_BTN).text
        )
        # Doi toi da 3 giay xem co thong bao xanh/do hoac cap nhat gio hang khong (khong quang TimeoutException neu he thong im lang)
        try:
            WebDriverWait(
                self.driver,
                3,
                ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
            ).until(
                lambda d: len(d.find_elements(*BaseLocators.ALERT_SUCCESS)) > 0
                or len(d.find_elements(*BaseLocators.ALERT_DANGER)) > 0
                or self.get_cart_header_text() != old_cart
            )
        except TimeoutException:
            pass
