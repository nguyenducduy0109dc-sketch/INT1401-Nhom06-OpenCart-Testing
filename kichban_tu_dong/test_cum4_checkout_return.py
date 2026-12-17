# -*- coding: utf-8 -*-
"""
Bộ kịch bản kiểm thử tự động Cụm 4: Đặt hàng Checkout 6 bước Accordion, Lịch sử đơn & Đổi trả (25 ca: TC-75 -> TC-99).
Áp dụng đầy đủ kiến thức thực hành Tuần 6 -> Tuần 11.
"""
import os
import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from pages.account_page import AccountPage
from pages.product_page import ProductPage
from pages.cart_page import CartPage
from pages.checkout_return_page import CheckoutReturnPage
from pages.cum1_cum4_cum5_locators import CheckoutReturnLocators
from pages.elements import ZoneOptionsLoaded

ANH_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "anh"))
os.makedirs(ANH_DIR, exist_ok=True)


@pytest.fixture(scope="module")
def buyer_ctx():
    ts = int(time.time() * 1000)
    return {
        "email": f"n06_cum4_{ts}@example.com",
        "password": "Test@1234",
        "ready": False,
        "order_placed": False,
        "order_id": None,
    }


def _ensure_buyer_with_address(driver, buyer_ctx):
    if not buyer_ctx["ready"]:
        acc = AccountPage(driver)
        acc.open_register()
        acc.submit_register_form(
            firstname="Duy Anh",
            lastname="Do",
            email=buyer_ctx["email"],
            telephone="0912345678",
            password=buyer_ctx["password"],
        )
        acc.add_new_address(
            firstname="Duy Anh",
            lastname="Do",
            address1="12 Chua Boc",
            city="Ha Noi",
            postcode="100000",
            country_text="Viet Nam",
            zone_text="Ha Noi",
            set_default=True,
        )
        buyer_ctx["ready"] = True
        acc.ensure_logged_out()


def _prepare_logged_in_cart_with_hp(driver, buyer_ctx):
    _ensure_buyer_with_address(driver, buyer_ctx)
    acc = AccountPage(driver)
    acc.open_login()
    acc.login(buyer_ctx["email"], buyer_ctx["password"])
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.ensure_usd()
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)


def _ensure_completed_order(driver, buyer_ctx):
    if not buyer_ctx["order_placed"]:
        _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
        chk = CheckoutReturnPage(driver)
        chk.open_checkout()
        chk.use_existing_billing_and_delivery_addresses()
        chk.complete_step4_delivery_method("Giao gio hanh chinh")
        chk.submit_step5_payment_method(agree_terms=True)
        chk.click_confirm_order()
        buyer_ctx["order_placed"] = True


def test_tc75_checkout_blocked_when_cart_empty(driver):
    """TC-75: Chặn mở quy trình Checkout khi Giỏ hàng đang trống."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    assert "route=checkout/cart" in driver.current_url
    assert "Your shopping cart is empty!" in cart.get_content_text()


def test_tc76_checkout_blocked_when_item_out_of_stock(driver):
    """TC-76: Chặn mở Checkout khi mặt hàng trong giỏ vượt tồn kho (***)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.open_product(43)
    prod.add_to_cart_with_qty(5000)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    assert "route=checkout/cart" in driver.current_url
    assert "Products marked with *** are not available" in cart.get_danger_alert_text()


def test_tc77_guest_cart_preserved_after_step1_login(driver, buyer_ctx):
    """TC-77: Giữ nguyên Giỏ hàng khi thêm hàng lúc Guest rồi Login ở Step 1 Checkout."""
    _ensure_buyer_with_address(driver, buyer_ctx)
    acc = AccountPage(driver)
    acc.ensure_logged_out()
    CartPage(driver).clear_cart_completely()
    prod = ProductPage(driver)
    prod.ensure_usd()
    prod.open_product(47)
    prod.add_to_cart_with_qty(1)

    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.login_at_step1_returning_customer(buyer_ctx["email"], buyer_ctx["password"])
    assert "1 item(s)" in prod.get_header_cart_text()


def test_tc78_checkout_existing_billing_and_delivery_address(driver, buyer_ctx):
    """TC-78: Chọn địa chỉ có sẵn (Existing Address) cho Billing & Delivery -> mở Step 4."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    assert driver.find_element(*CheckoutReturnLocators.PANEL_STEP4).is_displayed()


def test_tc79_checkout_step2_new_address_empty_required_fields(driver, buyer_ctx):
    """TC-79: Chặn qua Step 2 khi chọn Địa chỉ mới nhưng bỏ trống các trường (*)."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.submit_new_billing_address(firstname="", lastname="", addr1="", city="")
    errs = chk.get_step2_errors()
    assert "First Name must be between 1 and 32 characters!" in errs
    assert "Address 1 must be between 3 and 128 characters!" in errs


def test_tc80_checkout_step2_address1_lower_boundary_2_and_3_chars(driver, buyer_ctx):
    """TC-80: Kiểm tra biên dưới trường Address 1 tại Checkout (2 ký tự lỗi, 3 ký tự hợp lệ)."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.submit_new_billing_address(addr1="AB")
    assert "Address 1 must be between 3 and 128 characters!" in chk.get_step2_errors()

    chk.submit_new_billing_address(addr1="ABC")
    assert driver.find_element(*CheckoutReturnLocators.PANEL_STEP3).is_displayed()


def test_tc81_checkout_step2_city_lower_boundary_1_and_2_chars(driver, buyer_ctx):
    """TC-81: Kiểm tra biên dưới trường City tại Checkout (1 ký tự lỗi, 2 ký tự hợp lệ)."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.submit_new_billing_address(city="H")
    assert "City must be between 2 and 128 characters!" in chk.get_step2_errors()

    chk.submit_new_billing_address(city="HN")
    assert driver.find_element(*CheckoutReturnLocators.PANEL_STEP3).is_displayed()


def test_tc82_checkout_step2_postcode_boundaries_1_and_11_chars(driver, buyer_ctx):
    """TC-82: Kiểm tra ngoài biên trường Post Code (1 & 11 ký tự) với quốc gia United Kingdom."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.submit_new_billing_address(country="United Kingdom", zone="Aberdeen", postcode="1")
    assert "Postcode must be between 2 and 10 characters!" in chk.get_step2_errors()

    chk.submit_new_billing_address(country="United Kingdom", zone="Aberdeen", postcode="1" * 11)
    assert "Postcode must be between 2 and 10 characters!" in chk.get_step2_errors()


def test_tc83_checkout_step2_ajax_zone_reload_on_country_change(driver, buyer_ctx):
    """TC-83: Kiểm tra nạp động Tỉnh/Thành (AJAX Custom Wait __call__) khi đổi Quốc gia sang Viet Nam."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.select_new_billing_address_mode()
    Select(driver.find_element(*CheckoutReturnLocators.PAY_COUNTRY)).select_by_visible_text("Viet Nam")
    matched = chk.wait.until(ZoneOptionsLoaded(CheckoutReturnLocators.PAY_ZONE, "Ha Noi"))
    assert "Ha Noi" in matched


def test_tc84_checkout_step4_flat_shipping_and_comment(driver, buyer_ctx):
    """TC-84: Chọn phương thức giao hàng Flat Shipping Rate & lưu ghi chú ở Step 4."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method("Giao gio hanh chinh")
    assert driver.find_element(*CheckoutReturnLocators.PANEL_STEP5).is_displayed()


def test_tc85_checkout_step5_block_without_terms_agreement(driver, buyer_ctx):
    """TC-85: Chặn qua Step 5 Payment Method khi chưa tích Terms & Conditions."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method("Giao gio hanh chinh")
    chk.submit_step5_payment_method(agree_terms=False)
    assert "You must agree to the Terms & Conditions!" in chk.get_step5_alert_text()


def test_tc86_checkout_step5_accept_with_terms_agreement(driver, buyer_ctx):
    """TC-86: Chấp nhận Payment Method sau khi tích đồng ý Terms & Conditions."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method("Giao gio hanh chinh")
    chk.submit_step5_payment_method(agree_terms=True)
    assert driver.find_element(*CheckoutReturnLocators.PANEL_STEP6).is_displayed()


def test_tc87_checkout_reopen_step4_accordion_to_edit_comment(driver, buyer_ctx):
    """TC-87: Mở lại bước trước (Accordion Step 4) sửa ghi chú trước khi Confirm."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method("Ghi chu ban dau")
    chk.submit_step5_payment_method(agree_terms=True)
    chk.reopen_step4_from_accordion_and_update_comment("Giao gio hanh chinh")
    tbl_txt = chk.get_step6_confirm_table_text()
    assert "$105.00" in tbl_txt


def test_tc88_checkout_step6_verify_total_formula(driver, buyer_ctx):
    """TC-88: Đối chiếu công thức tính Tổng tiền tại Step 6 Confirm Order ($100 + $5 = $105)."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method("Giao gio hanh chinh")
    chk.submit_step5_payment_method(agree_terms=True)
    tbl_txt = chk.get_step6_confirm_table_text()
    assert "$100.00" in tbl_txt and "$5.00" in tbl_txt and "$105.00" in tbl_txt


def test_tc89_checkout_confirm_order_and_empty_cart(driver, buyer_ctx):
    """TC-89: Hoàn tất đặt hàng (Confirm Order) và tự động làm rỗng giỏ hàng."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method("Giao gio hanh chinh")
    chk.submit_step5_payment_method(agree_terms=True)
    chk.click_confirm_order()
    buyer_ctx["order_placed"] = True
    assert "Your order has been placed!" in driver.find_element(By.ID, "content").text
    assert "0 item(s) - $0.00" in ProductPage(driver).get_header_cart_text()
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-89-L2.png"))


def test_tc90_checkout_browser_back_after_order_success(driver, buyer_ctx):
    """TC-90: Nhấn nút driver.back() trình duyệt (Tuần 8 - W4) sau khi đặt hàng thành công."""
    _prepare_logged_in_cart_with_hp(driver, buyer_ctx)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method("Giao gio hanh chinh")
    chk.submit_step5_payment_method(agree_terms=True)
    chk.click_confirm_order()
    buyer_ctx["order_placed"] = True

    # Đang ở trang checkout/success -> nhấn nút Back trình duyệt quay lại mà không nhân đôi đơn hay phục hồi giỏ cũ
    orders_before = len(driver.find_elements(By.CSS_SELECTOR, "tbody tr"))
    driver.back()
    assert "0 item(s)" in ProductPage(driver).get_header_cart_text()


def test_tc91_order_history_latest_pending_order(driver, buyer_ctx):
    """TC-91: Tra cứu đơn hàng mới nhất xuất hiện trong Order History (By.TAG_NAME - Tuần 9 W1)."""
    _ensure_completed_order(driver, buyer_ctx)
    acc = AccountPage(driver)
    acc.open_login()
    acc.login(buyer_ctx["email"], buyer_ctx["password"])
    chk = CheckoutReturnPage(driver)
    latest = chk.get_latest_order_row_from_history()
    buyer_ctx["order_id"] = latest["order_id"].lstrip("#")
    assert latest["status"] == "Pending" and "$105.00" in latest["total"]


def test_tc92_order_information_matches_checkout_data(driver, buyer_ctx):
    """TC-92: Đối chiếu chi tiết hóa đơn (Order Information) với dữ liệu lúc đặt."""
    _ensure_completed_order(driver, buyer_ctx)
    acc = AccountPage(driver)
    acc.open_login()
    acc.login(buyer_ctx["email"], buyer_ctx["password"])
    info_txt = CheckoutReturnPage(driver).open_latest_order_detail()
    assert "12 Chua Boc" in info_txt and "Giao gio hanh chinh" in info_txt and "$105.00" in info_txt


def test_tc93_reorder_product_from_order_detail(driver, buyer_ctx):
    """TC-93: Đặt lại nhanh sản phẩm (Reorder) từ trang chi tiết đơn hàng cũ."""
    _ensure_completed_order(driver, buyer_ctx)
    acc = AccountPage(driver)
    acc.open_login()
    acc.login(buyer_ctx["email"], buyer_ctx["password"])
    CartPage(driver).clear_cart_completely()
    chk = CheckoutReturnPage(driver)
    chk.open_latest_order_detail()
    chk.click_reorder_on_order_detail()
    CartPage(driver).open_cart()
    rows = CartPage(driver).get_cart_table_rows_data()
    assert len(rows) >= 1 and "HP LP3065" in rows[0]["name"]
    CartPage(driver).clear_cart_completely()


def test_tc94_return_form_prefilled_from_order_detail(driver, buyer_ctx):
    """TC-94: Mở biểu mẫu Đổi trả (Return) kiểm tra get_attribute tự điền từ Order Information."""
    _ensure_completed_order(driver, buyer_ctx)
    acc = AccountPage(driver)
    acc.open_login()
    acc.login(buyer_ctx["email"], buyer_ctx["password"])
    chk = CheckoutReturnPage(driver)
    chk.open_latest_order_detail()
    chk.click_return_on_order_detail()
    vals = chk.get_prefilled_return_values()
    assert vals["order_id"] != "" and "HP LP3065" in vals["product"]


def test_tc95_return_submit_valid_request(driver, buyer_ctx):
    """TC-95: Gửi phiếu yêu cầu Đổi trả hàng (Product Returns) hợp lệ."""
    _ensure_completed_order(driver, buyer_ctx)
    acc = AccountPage(driver)
    acc.open_login()
    acc.login(buyer_ctx["email"], buyer_ctx["password"])
    chk = CheckoutReturnPage(driver)
    chk.open_latest_order_detail()
    chk.click_return_on_order_detail()
    chk.submit_return_request(select_reason=True, mark_opened=True)
    assert chk.is_return_submitted_success()
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-95-L2.png"))


def test_tc96_return_requests_history_list(driver, buyer_ctx):
    """TC-96: Tra cứu danh sách phiếu đổi trả trong mục Return Requests."""
    _ensure_completed_order(driver, buyer_ctx)
    acc = AccountPage(driver)
    acc.open_login()
    acc.login(buyer_ctx["email"], buyer_ctx["password"])
    driver.get(CheckoutReturnPage.RETURN_LIST_URL)
    txt = driver.find_element(By.ID, "content").text
    assert "Awaiting Products" in txt


def test_tc97_return_block_empty_order_id_and_product_name(driver, buyer_ctx):
    """TC-97: Chặn gửi phiếu Đổi trả khi bỏ trống Order ID và Product Name."""
    _ensure_completed_order(driver, buyer_ctx)
    acc = AccountPage(driver)
    acc.open_login()
    acc.login(buyer_ctx["email"], buyer_ctx["password"])
    chk = CheckoutReturnPage(driver)
    driver.get(CheckoutReturnPage.RETURN_ADD_URL)
    chk.ret_order_id = ""
    chk.ret_product_name = ""
    chk.ret_product_code = "Product 21"
    chk.submit_return_request(select_reason=True)
    errs = chk.get_return_field_errors()
    assert "Order ID required!" in errs
    assert "Product Name must be greater than 3 and less than 255 characters!" in errs


def test_tc98_return_block_missing_reason_selection(driver, buyer_ctx):
    """TC-98: Chặn gửi phiếu Đổi trả khi quên chọn Lý do (Reason for Return)."""
    _ensure_completed_order(driver, buyer_ctx)
    acc = AccountPage(driver)
    acc.open_login()
    acc.login(buyer_ctx["email"], buyer_ctx["password"])
    chk = CheckoutReturnPage(driver)
    chk.open_latest_order_detail()
    chk.click_return_on_order_detail()
    chk.submit_return_request(select_reason=False)
    assert "You must select a return product reason!" in chk.get_return_field_errors()


def test_tc99_return_reject_future_order_date_2099(driver, buyer_ctx):
    """
    TC-99: Kiểm tra nhập Ngày đặt hàng ở tương lai ('2099-12-31') khi Đổi trả.
    Nếu hệ thống không chặn ngày tương lai, script sẽ bắt lỗi thật BUG-07 và lưu ảnh anh/BUG-07.png.
    """
    _ensure_completed_order(driver, buyer_ctx)
    acc = AccountPage(driver)
    acc.open_login()
    acc.login(buyer_ctx["email"], buyer_ctx["password"])
    chk = CheckoutReturnPage(driver)
    chk.open_latest_order_detail()
    chk.click_return_on_order_detail()
    chk.submit_return_request(select_reason=True, override_date="2099-12-31")
    if chk.is_return_submitted_success():
        driver.save_screenshot(os.path.join(ANH_DIR, "BUG-07.png"))
    assert not chk.is_return_submitted_success(), (
        "BUG-07: Form Đổi trả hàng chấp nhận Ngày đặt hàng ở tương lai '2099-12-31' mà không báo lỗi!"
    )
