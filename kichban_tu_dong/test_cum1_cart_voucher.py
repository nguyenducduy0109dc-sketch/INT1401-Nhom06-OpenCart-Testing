import pytest
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage
from pages.product_page import ProductPage
from pages.cart_page import CartPage
from pages.voucher_page import VoucherPage
from pages.locators import BaseLocators


def test_tc00_smoke_homepage(driver):
    """TC-00: Kiem tra khoi dong va truy cap trang chu OpenCart Demo"""
    base = BasePage(driver)
    base.open_url("")
    assert base.find_visible(BaseLocators.LOGO).is_displayed()
    assert base.find_visible(BaseLocators.SEARCH_INPUT).is_displayed()
    assert "0 item(s)" in base.get_cart_header_text()


def test_tc01_add_product_min_boundary_qty_1(driver):
    """TC-01: Them san pham con hang HP LP3065 voi so luong bien toi thieu Qty = 1"""
    product = ProductPage(driver)
    cart = CartPage(driver)
    product.open_product(ProductPage.HP_LP3065_ID)
    product.ensure_usd_currency()
    product.add_to_cart_with_qty(1)

    success_msg = product.get_success_alert_text()
    assert "Success: You have added HP LP3065 to your shopping cart!" in success_msg
    assert "1 item(s) - $122.00" in product.get_cart_header_text()
    cart.clear_all_items()


def test_tc02_add_product_above_min_boundary_qty_2(driver):
    """TC-02: Them san pham HP LP3065 voi so luong ngay tren bien Qty = 2"""
    product = ProductPage(driver)
    cart = CartPage(driver)
    product.open_product(ProductPage.HP_LP3065_ID)
    product.add_to_cart_with_qty(2)

    cart.open_cart()
    page_txt = cart.get_page_text()
    assert "HP LP3065" in page_txt
    assert "$244.00" in page_txt
    cart.clear_all_items()


def test_tc03_reject_zero_quantity_on_pdp(driver):
    """TC-03 (Phat hien BUG-01): Tu choi them san pham khi nhap Qty = 0 tai trang chi tiet iMac"""
    product = ProductPage(driver)
    product.open_product(ProductPage.IMAC_ID)
    product.add_to_cart_with_qty(0)

    success_msg = product.get_success_alert_text(timeout=3)
    assert success_msg == "", (
        f"Vi pham YC-02 (BUG-01): Nhap Qty = 0 nhung he thong van bao xanh '{success_msg}'"
    )


def test_tc04_reject_negative_quantity_on_pdp(driver):
    """TC-04 (Phat hien BUG-02): Tu choi them san pham va phai hien canh bao loi khi nhap Qty = -1"""
    product = ProductPage(driver)
    product.open_product(ProductPage.IMAC_ID)
    product.add_to_cart_with_qty(-1)

    success_msg = product.get_success_alert_text(timeout=2)
    danger_msg = product.get_danger_alert_text(timeout=2)
    assert success_msg == "" and danger_msg != "", (
        f"Vi pham YC-02 (BUG-02): Nhap Qty = -1 nhung he thong khong hien bat ky canh bao loi nao (success='{success_msg}', danger='{danger_msg}')"
    )


def test_tc05_reject_alphabetic_quantity_on_pdp(driver):
    """TC-05 (Phat hien BUG-03): Tu choi them san pham khi nhap chu cai 'abc' vao o Qty"""
    product = ProductPage(driver)
    product.open_product(ProductPage.IMAC_ID)
    product.add_to_cart_with_qty("abc")

    success_msg = product.get_success_alert_text(timeout=3)
    assert success_msg == "", (
        f"Vi pham YC-02 (BUG-03): Nhap Qty = 'abc' nhung he thong van bao xanh '{success_msg}'"
    )


def test_tc06_update_valid_quantity_in_cart(driver):
    """TC-06: Cap nhat tang so luong hop le Qty = 3 trong trang Shopping Cart"""
    product = ProductPage(driver)
    cart = CartPage(driver)
    product.open_product(ProductPage.HP_LP3065_ID)
    product.add_to_cart_with_qty(1)

    cart.open_cart()
    cart.update_first_item_qty(3)
    assert "Success: You have modified your shopping cart!" in cart.get_success_alert_text()
    assert "$366.00" in cart.get_page_text()
    cart.clear_all_items()


def test_tc07_update_negative_quantity_in_cart(driver):
    """TC-07 (Phat hien BUG-04): Cap nhat so luong am (-5) trong Shopping Cart phai bao loi chu khong tu xoa mat SP"""
    product = ProductPage(driver)
    cart = CartPage(driver)
    product.open_product(ProductPage.HP_LP3065_ID)
    product.add_to_cart_with_qty(1)

    cart.open_cart()
    cart.update_first_item_qty(-5)
    danger_msg = cart.get_danger_alert_text(timeout=3)
    rows_left = cart.get_rows_count()
    assert danger_msg != "" and rows_left == 1, (
        "Vi pham YC-03 (BUG-04): Nhap -5 trong Shopping Cart he thong tu xoa SP ma khong hien canh bao loi so am!"
    )


def test_tc08_exceed_stock_warning_in_cart(driver):
    """TC-08: Canh bao vuot ton kho (***) khi dat so luong MacBook = 5000"""
    product = ProductPage(driver)
    cart = CartPage(driver)
    product.open_product(ProductPage.MACBOOK_ID)
    product.add_to_cart_with_qty(5000)

    cart.open_cart()
    danger_msg = cart.get_danger_alert_text()
    assert "Products marked with *** are not available in the desired quantity or not in stock!" in danger_msg
    cart.clear_all_items()


def test_tc09_empty_coupon_code_warning(driver):
    """TC-09: Bao loi khi bam Apply Coupon nhung de trong ma giam gia"""
    product = ProductPage(driver)
    cart = CartPage(driver)
    product.open_product(ProductPage.HP_LP3065_ID)
    product.add_to_cart_with_qty(1)

    cart.open_cart()
    cart.apply_coupon("")
    assert "Warning: Please enter a coupon code!" in cart.get_danger_alert_text()
    cart.clear_all_items()


def test_tc10_invalid_coupon_code_warning(driver):
    """TC-10: Bao loi khi nhap ma Coupon khong ton tai hoac het han"""
    product = ProductPage(driver)
    cart = CartPage(driver)
    product.open_product(ProductPage.HP_LP3065_ID)
    product.add_to_cart_with_qty(1)

    cart.open_cart()
    cart.apply_coupon("SALE2026INVALID")
    assert "Warning: Coupon is either invalid, expired or reached its usage limit!" in cart.get_danger_alert_text()
    cart.clear_all_items()


def test_tc11_voucher_below_min_boundary_099(driver):
    """TC-11: Tu choi mua Gift Certificate khi menh gia ngay duoi bien duoi ($0.99)"""
    voucher = VoucherPage(driver)
    voucher.open_voucher_page()
    voucher.ensure_usd_currency()
    voucher.open_voucher_page()
    voucher.submit_voucher(amount="0.99")

    err = voucher.get_amount_error_text()
    assert "Amount must be between $1.00 and $1,000.00!" in err


def test_tc12_voucher_valid_exact_boundaries_1_and_1000(driver):
    """TC-12: Mua thanh cong Gift Certificate tai dung bien duoi ($1.00) va bien tren ($1000.00)"""
    voucher = VoucherPage(driver)
    cart = CartPage(driver)

    for valid_amount in ("1.00", "1000.00"):
        voucher.open_voucher_page()
        voucher.submit_voucher(amount=valid_amount)
        voucher.wait.until(EC.url_contains("route=account/voucher/success"))

    cart.open_cart()
    page_txt = cart.get_page_text()
    assert "$1.00" in page_txt and "$1,000.00" in page_txt
    cart.clear_all_items()


def test_tc13_voucher_above_max_boundary_1000_01(driver):
    """TC-13: Tu choi mua Gift Certificate khi menh gia ngay tren bien tren ($1000.01)"""
    voucher = VoucherPage(driver)
    voucher.open_voucher_page()
    voucher.submit_voucher(amount="1000.01", theme="christmas")

    err = voucher.get_amount_error_text()
    assert "Amount must be between $1.00 and $1,000.00!" in err


def test_tc14_estimate_shipping_and_taxes(driver):
    """TC-14: Uoc tinh va ap dung phi van chuyen Flat Shipping Rate ($5.00) thanh cong"""
    product = ProductPage(driver)
    cart = CartPage(driver)
    product.open_product(ProductPage.HP_LP3065_ID)
    product.add_to_cart_with_qty(1)

    cart.open_cart()
    cart.estimate_and_apply_shipping("Viet Nam", "Ha Noi", "100000")
    page_txt = cart.get_page_text()
    assert "Flat Shipping Rate: $5.00" in page_txt
    assert "$105.00" in page_txt
    cart.clear_all_items()
