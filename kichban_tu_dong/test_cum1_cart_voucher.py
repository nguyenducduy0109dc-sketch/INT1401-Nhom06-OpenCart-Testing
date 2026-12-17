# -*- coding: utf-8 -*-
"""
Bộ kịch bản kiểm thử tự động Cụm 1: Giỏ hàng, Coupon, Gift Certificate & Phí Ship (23 ca tự động).
(2 ca thuần rà soát bố cục thẩm mỹ GUI là TC-17 và TC-20 được giữ ở Kiểm thử bằng tay).
Áp dụng đầy đủ kiến thức thực hành Tuần 6 -> Tuần 11.
"""
import os
import pytest
from pages.product_page import ProductPage
from pages.cart_page import CartPage
from pages.voucher_page import VoucherPage
from pages.cum1_cum4_cum5_locators import HomeAndHeaderLocators

ANH_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "anh"))
os.makedirs(ANH_DIR, exist_ok=True)


def test_tc00_home_smoke_test(driver):
    """TC-00: Smoke Test kiểm tra tải Trang chủ OpenCart."""
    prod = ProductPage(driver)
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod.ensure_usd()
    assert driver.find_element(*HomeAndHeaderLocators.LOGO).is_displayed()
    assert driver.find_element(*HomeAndHeaderLocators.SEARCH_INPUT).is_displayed()
    assert "0 item(s) - $0.00" in prod.get_header_cart_text()
    assert len(driver.find_elements(*HomeAndHeaderLocators.FEATURED_CARDS)) >= 4
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-00-L2.png"))


def test_tc01_add_to_cart_min_boundary_qty_1(driver):
    """TC-01: Thêm SP vào giỏ tại biên dưới hợp lệ (Qty = 1) kèm Custom Wait __call__ (Tuần 7 - W2)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.ensure_usd()
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)
    assert "Success: You have added HP LP3065" in prod.get_success_alert_text()
    header_txt = prod.wait_for_header_cart_contains("1 item(s) - $122.00")
    assert "1 item(s) - $122.00" in header_txt
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-01-L2.png"))


def test_tc02_add_to_cart_above_min_qty_2(driver):
    """TC-02: Thêm SP vào giỏ ngay trên biên dưới (Qty = 2), đọc bảng bằng By.TAG_NAME (Tuần 9 - W1)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.ensure_usd()
    prod.open_product(47)
    prod.add_to_cart_with_qty(2)
    cart.open_cart()
    rows = cart.get_cart_table_rows_data()
    assert len(rows) == 1 and rows[0]["qty"] == "2" and "$244.00" in rows[0]["total"]


def test_tc03_reject_add_to_cart_zero_qty(driver):
    """TC-03: Từ chối thêm SP khi nhập số lượng biên Qty = 0 (Bắt BUG-01)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.open_product(41)
    prod.add_to_cart_with_qty(0)
    succ = prod.get_success_alert_text()
    if "Success:" in succ:
        driver.save_screenshot(os.path.join(ANH_DIR, "BUG-01.png"))
    assert "Success:" not in succ, "BUG-01: Nhập Qty = 0 vẫn hiện thông báo xanh Success giả!"


def test_tc04_reject_add_to_cart_negative_qty(driver):
    """TC-04: Từ chối thêm SP khi nhập số lượng âm Qty = -1 (Bắt BUG-02)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.open_product(41)
    prod.add_to_cart_with_qty(-1)
    succ = prod.get_success_alert_text()
    if "Success:" in succ:
        driver.save_screenshot(os.path.join(ANH_DIR, "BUG-02.png"))
    assert "Success:" not in succ, "BUG-02: Nhập Qty = -1 vẫn hiện thông báo xanh Success giả!"


def test_tc05_reject_add_to_cart_alphabetic_qty(driver):
    """TC-05: Từ chối thêm SP khi nhập chữ cái 'abc' vào ô Qty (Bắt BUG-03)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.open_product(41)
    prod.add_to_cart_with_qty("abc")
    succ = prod.get_success_alert_text()
    if "Success:" in succ:
        driver.save_screenshot(os.path.join(ANH_DIR, "BUG-03.png"))
    assert "Success:" not in succ, "BUG-03: Nhập Qty = 'abc' vẫn hiện thông báo xanh Success giả!"


def test_tc06_update_cart_valid_qty_with_enter_key(driver):
    """TC-06: Cập nhật tăng số lượng hợp lệ lên 3 trong Shopping Cart bằng phím Keys.ENTER (Tuần 6 - W1)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.ensure_usd()
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)
    cart.open_cart()
    cart.update_first_item_quantity(3, submit_with_enter=True)
    assert "Success: You have modified your shopping cart!" in cart.get_success_alert_text()
    rows = cart.get_cart_table_rows_data()
    assert rows[0]["qty"] == "3" and "$366.00" in rows[0]["total"]


def test_tc07_update_cart_negative_qty_error(driver):
    """TC-07: Báo lỗi khi cập nhật số lượng âm (-5) trong Giỏ hàng (Bắt BUG-04)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)
    cart.open_cart()
    cart.update_first_item_quantity(-5, submit_with_enter=False)
    rows = cart.get_cart_table_rows_data()
    if len(rows) == 0:
        driver.save_screenshot(os.path.join(ANH_DIR, "BUG-04.png"))
    assert len(rows) > 0, "BUG-04: Nhập số lượng âm -5 tự động xóa mất sản phẩm mà không cảnh báo lỗi!"


def test_tc08_out_of_stock_warning_asterisks(driver):
    """TC-08: Cảnh báo dấu *** khi đặt số lượng vượt tồn kho (MacBook Qty = 5000)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.open_product(43)
    prod.add_to_cart_with_qty(5000)
    cart.open_cart()
    assert "Products marked with *** are not available" in cart.get_danger_alert_text()


def test_tc09_apply_empty_coupon_warning(driver):
    """TC-09: Cảnh báo khi bấm Apply Coupon nhưng để trống mã."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)
    cart.open_cart()
    cart.apply_coupon("")
    assert "Warning: Please enter a coupon code!" in cart.get_danger_alert_text()


def test_tc10_apply_invalid_coupon_rejected(driver):
    """TC-10: Từ chối khi nhập Mã giảm giá không tồn tại/hết hạn."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)
    cart.open_cart()
    cart.apply_coupon("SALE2026INVALID")
    assert "Coupon is either invalid, expired or reached its usage limit!" in cart.get_danger_alert_text()


def test_tc11_voucher_amount_under_min_099(driver):
    """TC-11: Chặn mua Gift Certificate dưới biên dưới ($0.99)."""
    v = VoucherPage(driver)
    v.purchase_gift_certificate(amount="0.99")
    assert not v.is_purchase_submitted_success()
    assert "Amount must be between $1.00 and $1,000.00!" in v.get_field_errors()


def test_tc12_voucher_amount_at_both_boundaries_1_and_1000(driver):
    """TC-12: Mua Gift Certificate tại đúng 2 đầu biên ($1.00 & $1,000.00)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    ProductPage(driver).ensure_usd()
    v = VoucherPage(driver)
    v.purchase_gift_certificate(amount="1.00", to_email="b1@example.com")
    assert v.is_purchase_submitted_success()
    v.purchase_gift_certificate(amount="1000.00", to_email="b1000@example.com")
    assert v.is_purchase_submitted_success()
    cart.open_cart()
    txt = cart.get_content_text()
    assert "$1.00" in txt and "$1,000.00" in txt
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-12-L2.png"))


def test_tc13_voucher_amount_over_max_1000_01(driver):
    """TC-13: Chặn mua Gift Certificate vượt biên trên ($1,000.01)."""
    v = VoucherPage(driver)
    v.purchase_gift_certificate(amount="1000.01")
    assert not v.is_purchase_submitted_success()
    assert "Amount must be between $1.00 and $1,000.00!" in v.get_field_errors()


def test_tc14_estimate_and_apply_flat_shipping_rate(driver):
    """TC-14: Ước tính & áp phí vận chuyển Flat Rate $5.00 kèm chụp element.screenshot() (Tuần 8 - W3)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.ensure_usd()
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)
    cart.open_cart()
    cart.estimate_and_apply_shipping("Viet Nam", "Ha Noi", "100000")
    assert "shipping estimate has been applied" in cart.get_success_alert_text()
    txt = cart.get_content_text()
    assert "Flat Shipping Rate" in txt and "$105.00" in txt
    cart.capture_totals_screenshot(os.path.join(ANH_DIR, "TC-14-totals-element.png"))
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-14-L2.png"))


def test_tc15_accumulate_qty_when_adding_same_product_twice(driver):
    """TC-15: Cộng dồn số lượng khi thêm trùng 1 sản phẩm 2 lần liên tiếp (1 + 2 = 3)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.ensure_usd()
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)
    prod.add_to_cart_with_qty(2)
    cart.open_cart()
    rows = cart.get_cart_table_rows_data()
    assert len(rows) == 1 and rows[0]["qty"] == "3" and "$366.00" in rows[0]["total"]


def test_tc16_block_product_missing_required_option(driver):
    """TC-16: Chặn thêm SP có tùy chọn bắt buộc (Canon EOS 5D ID=30) khi bỏ trống Select (*)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.open_product(30)
    prod.add_to_cart_with_qty(1)
    assert "Select required!" in prod.get_field_error_texts()


def test_tc18_remove_item_from_header_minicart_dropdown(driver):
    """TC-18: Xóa nhanh sản phẩm bằng nút (x) trên Mini-Cart Dropdown Header."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.ensure_usd()
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)
    prod.wait_for_header_cart_contains("1 item(s)")
    updated_txt = prod.remove_first_item_from_minicart()
    assert "0 item(s) - $0.00" in updated_txt


def test_tc19_remove_item_by_updating_qty_to_zero(driver):
    """TC-19: Xóa mặt hàng hợp lệ khi cập nhật Quantity = 0 trong Shopping Cart."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)
    cart.open_cart()
    cart.update_first_item_quantity(0, submit_with_enter=True)
    assert "Your shopping cart is empty!" in cart.get_content_text()


def test_tc21_voucher_block_when_nonrefundable_unchecked(driver):
    """TC-21: Chặn mua Gift Certificate khi bỏ tích checkbox đồng ý không hoàn tiền."""
    v = VoucherPage(driver)
    v.purchase_gift_certificate(amount="50.00", agree=False)
    assert not v.is_purchase_submitted_success()
    assert "You must agree that the gift certificates are non-refundable!" in v.get_danger_banner()


def test_tc22_voucher_block_invalid_recipient_email(driver):
    """TC-22: Chặn mua Gift Certificate khi Email người nhận sai định dạng."""
    v = VoucherPage(driver)
    v.purchase_gift_certificate(amount="50.00", to_email="nguoinhan_khong_a_cong", bypass_html5=True)
    assert not v.is_purchase_submitted_success()
    assert "E-Mail Address does not appear to be valid!" in v.get_field_errors()


def test_tc23_voucher_recipient_name_over_max_65_chars(driver):
    """TC-23: Kiểm tra vượt biên trên Tên người nhận Gift Certificate (65 ký tự > 64)."""
    v = VoucherPage(driver)
    v.purchase_gift_certificate(amount="50.00", to_name="N" * 65)
    assert not v.is_purchase_submitted_success()
    assert "Recipient's Name must be between 1 and 64 characters!" in v.get_field_errors()


def test_tc24_estimate_shipping_missing_region_state(driver):
    """TC-24: Chặn Ước tính phí vận chuyển khi bỏ trống Tỉnh/Thành (select_by_index(0) - Tuần 6 W2)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)
    cart.open_cart()
    cart.estimate_and_apply_shipping("Viet Nam", zone_text="", postcode="100000")
    assert "Please select a region / state!" in cart.get_field_danger_text()
