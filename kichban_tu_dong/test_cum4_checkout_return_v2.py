# -*- coding: utf-8 -*-
"""
Bộ kịch bản kiểm thử tự động Cụm 4: Checkout 6 bước, Lịch sử đơn & Đổi trả (25 ca: TC-75 -> TC-99).
Đã cập nhật đồng bộ theo bộ Test Case thuần hộp đen v5 (DT05_Checkout_TestCases-v5.xlsx).

Phạm vi yêu cầu Jira:
- DT05-61 (YC-21): TC-75, TC-76, TC-77
- DT05-62 (YC-22): TC-78, TC-79, TC-80, TC-81, TC-82
- DT05-63 (YC-23): TC-83, TC-84, TC-85, TC-86
- DT05-64 (YC-24): TC-87, TC-88, TC-89, TC-90
- DT05-65 (YC-25): TC-91, TC-92, TC-93
- DT05-66 (YC-26): TC-94, TC-95, TC-96
- DT05-67 (YC-27): TC-97, TC-98, TC-99

Lưu ý tương thích:
- Tái sử dụng toàn bộ method/locator đã xác nhận trong pages/ từ bản gốc.
- Các thao tác mới (Guest Checkout, popup Terms & Conditions, đếm đơn Order History,
  xóa toàn bộ ô bắt buộc form Returns) dùng selector chuẩn giao diện OpenCart/TutorialsNinja Demo;
  hãy đối chiếu lại nếu dự án có đổi ID/class trong pages/cum1_cum4_cum5_locators.py.
- Đang giữ sản phẩm còn hàng HP LP3065 (id=47, Product 21) đã chạy ổn định ở bản gốc;
  nếu muốn chuyển sang dữ liệu mẫu MacBook trong Excel v5, chỉ cần đổi 3 hằng số PRODUCT_IN_STOCK_* bên dưới.
"""
from datetime import datetime, timedelta
from decimal import Decimal
import os
import re
import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from pages.account_page import AccountPage
from pages.cart_page import CartPage
from pages.checkout_return_page import CheckoutReturnPage
from pages.cum1_cum4_cum5_locators import CheckoutReturnLocators
from pages.elements import ZoneOptionsLoaded
from pages.product_page import ProductPage

ANH_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "anh"))
os.makedirs(ANH_DIR, exist_ok=True)

# Cấu hình dữ liệu sản phẩm dùng chung
# (Đổi sang 43 / "MacBook" / "Product 16" nếu muốn khớp 100% tên mẫu trong Excel v5)
PRODUCT_IN_STOCK_ID = 47
PRODUCT_IN_STOCK_NAME = "HP LP3065"
PRODUCT_IN_STOCK_CODE = "Product 21"

# Sản phẩm vượt số lượng tồn kho (hiện dấu ***) — giữ product_id=43, qty=5000 như bản gốc đã xác nhận
PRODUCT_OVERSTOCK_ID = 43
OVERSTOCK_QTY = 5000

DEFAULT_ORDER_COMMENT = "Giao giờ hành chính"
UPDATED_ORDER_COMMENT = "Giao sau 17h"
DEFAULT_RETURN_COMMENT = "Máy không lên nguồn khi nhận hàng"


@pytest.fixture(scope="module")
def buyer_ctx():
    ts = int(time.time() * 1000)
    return {
        "firstname": "Duy Anh",
        "lastname": "Do",
        "email": f"n06_cum4_{ts}@example.com",
        "telephone": "0912345678",
        "password": "Test@1234",
        "address1": "12 Chua Boc",
        "city": "Ha Noi",
        "postcode": "100000",
        "country": "Viet Nam",
        "zone": "Ha Noi",
        "ready": False,
        "order_placed": False,
        "order_id": None,
        "order_total": None,
        "order_comment": DEFAULT_ORDER_COMMENT,
        "return_submitted": False,
    }


# ------------------------------------------------------------------------------
# Helper dùng chung (giữ sạch code test & tránh lặp thao tác)
# ------------------------------------------------------------------------------
def _is_displayed(driver, by, value):
    els = driver.find_elements(by, value)
    return any(el.is_displayed() for el in els)


def _ensure_buyer_with_address(driver, buyer_ctx):
    if not buyer_ctx["ready"]:
        acc = AccountPage(driver)
        acc.open_register()
        acc.submit_register_form(
            firstname=buyer_ctx["firstname"],
            lastname=buyer_ctx["lastname"],
            email=buyer_ctx["email"],
            telephone=buyer_ctx["telephone"],
            password=buyer_ctx["password"],
        )
        acc.add_new_address(
            firstname=buyer_ctx["firstname"],
            lastname=buyer_ctx["lastname"],
            address1=buyer_ctx["address1"],
            city=buyer_ctx["city"],
            postcode=buyer_ctx["postcode"],
            country_text=buyer_ctx["country"],
            zone_text=buyer_ctx["zone"],
            set_default=True,
        )
        buyer_ctx["ready"] = True
        acc.ensure_logged_out()


def _login_buyer_clean(driver, buyer_ctx):
    _ensure_buyer_with_address(driver, buyer_ctx)
    acc = AccountPage(driver)
    acc.ensure_logged_out()
    acc.open_login()
    acc.login(buyer_ctx["email"], buyer_ctx["password"])


def _prepare_logged_in_cart(driver, buyer_ctx, qty=1):
    _login_buyer_clean(driver, buyer_ctx)
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.ensure_usd()
    prod.open_product(PRODUCT_IN_STOCK_ID)
    prod.add_to_cart_with_qty(qty)


def _prepare_guest_cart(driver, qty=1):
    acc = AccountPage(driver)
    acc.ensure_logged_out()
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.ensure_usd()
    prod.open_product(PRODUCT_IN_STOCK_ID)
    prod.add_to_cart_with_qty(qty)


def _open_guest_step2_billing(driver, chk):
    """Mở bước 1 Checkout, chọn Guest Checkout -> nhấn Continue để mở biểu mẫu trống bước 2."""
    chk.open_checkout()
    wait = chk.wait
    guest_radio = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "input[name='account'][value='guest']"))
    )
    guest_radio.click()
    wait.until(EC.element_to_be_clickable((By.ID, "button-account"))).click()
    wait.until(EC.visibility_of_element_located((By.ID, "input-payment-firstname")))


def _select_zone_with_fallback(driver, wait, country_text, preferred_zones):
    """Chọn Country và chờ danh sách Region / State cập nhật rồi chọn zone hợp lệ."""
    Select(driver.find_element(*CheckoutReturnLocators.PAY_COUNTRY)).select_by_visible_text(country_text)
    wait.until(EC.presence_of_element_located(CheckoutReturnLocators.PAY_ZONE))

    def _zones_ready(_d):
        opts = [o.text.strip() for o in Select(_d.find_element(*CheckoutReturnLocators.PAY_ZONE)).options]
        return len(opts) > 1

    wait.until(_zones_ready)
    sel = Select(driver.find_element(*CheckoutReturnLocators.PAY_ZONE))
    opts = [o.text.strip() for o in sel.options]
    for z in preferred_zones:
        if z in opts:
            sel.select_by_visible_text(z)
            return z
    for o in opts:
        if o and "Please Select" not in o:
            sel.select_by_visible_text(o)
            return o
    raise AssertionError(f"Không tìm thấy tùy chọn Region / State hợp lệ cho quốc gia '{country_text}'")


def _fill_guest_billing_form(
    driver,
    wait,
    firstname="Minh",
    lastname="Nguyen",
    email=None,
    telephone="0912345678",
    address1="123 Le Loi",
    city="London",
    postcode="10000",
    country="United Kingdom",
    preferred_zones=("Greater London", "Aberdeen"),
):
    field_values = {
        "input-payment-firstname": firstname,
        "input-payment-lastname": lastname,
        "input-payment-email": email if email is not None else f"dt05_guest_{int(time.time() * 1000)}@example.com",
        "input-payment-telephone": telephone,
        "input-payment-address-1": address1,
        "input-payment-city": city,
        "input-payment-postcode": postcode,
    }
    for el_id, val in field_values.items():
        el = wait.until(EC.visibility_of_element_located((By.ID, el_id)))
        el.clear()
        if val:
            el.send_keys(val)
    if country:
        _select_zone_with_fallback(driver, wait, country, preferred_zones)


def _click_guest_continue_and_collect_errors(driver, wait):
    # Xóa các thông báo lỗi cũ trong DOM trước khi bấm Continue để tránh đọc nhầm lỗi cũ từ AJAX lần trước
    driver.execute_script(
        "document.querySelectorAll('#collapse-payment-address .text-danger').forEach(e => e.remove());"
    )
    wait.until(EC.element_to_be_clickable((By.ID, "button-guest"))).click()
    wait.until(
        lambda d: d.find_elements(By.CSS_SELECTOR, "#collapse-payment-address .text-danger")
        or _is_displayed(d, *CheckoutReturnLocators.PANEL_STEP3)
    )
    errs = [
        el.text.strip()
        for el in driver.find_elements(By.CSS_SELECTOR, "#collapse-payment-address .text-danger")
        if el.text.strip()
    ]
    return " | ".join(errs)


def _parse_money(text):
    m = re.search(r"-?\d[\d,]*\.?\d*", text)
    if not m:
        raise ValueError(f"Không tách được số tiền từ chuỗi: {text!r}")
    return Decimal(m.group(0).replace(",", "")).quantize(Decimal("0.01"))


def _get_step6_totals_breakdown(driver):
    """Đọc bảng tổng hợp ở bước 6 (Confirm Order) thành list (label, amount_decimal)."""
    rows = driver.find_elements(By.CSS_SELECTOR, "#collapse-checkout-confirm table tfoot tr")
    items = []
    for tr in rows:
        cells = tr.find_elements(By.TAG_NAME, "td")
        if len(cells) >= 2:
            label = cells[-2].text.strip().rstrip(":")
            val_text = cells[-1].text.strip()
            items.append((label, val_text, _parse_money(val_text)))
    return items


def _count_order_history_rows(driver, wait):
    """Mở My Account > Order History và đếm số dòng đơn hàng hiện có."""
    _open_my_account_menu_item(driver, wait, "Order History")
    wait.until(EC.presence_of_element_located((By.ID, "content")))
    rows = driver.find_elements(By.CSS_SELECTOR, "#content table tbody tr")
    return len(rows)


def _open_my_account_menu_item(driver, wait, link_text):
    toggle = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[title='My Account']")))
    toggle.click()
    item = wait.until(EC.element_to_be_clickable((By.LINK_TEXT, link_text)))
    item.click()


def _ensure_completed_order(driver, buyer_ctx):
    if not buyer_ctx["order_placed"]:
        _prepare_logged_in_cart(driver, buyer_ctx, qty=1)
        chk = CheckoutReturnPage(driver)
        chk.open_checkout()
        chk.use_existing_billing_and_delivery_addresses()
        chk.complete_step4_delivery_method(buyer_ctx["order_comment"])
        chk.submit_step5_payment_method(agree_terms=True)
        totals = _get_step6_totals_breakdown(driver)
        for lbl, raw_txt, _ in totals:
            if lbl.strip().lower() == "total":
                buyer_ctx["order_total"] = raw_txt
                break
        chk.click_confirm_order()
        buyer_ctx["order_placed"] = True


def _ensure_submitted_return(driver, buyer_ctx):
    _ensure_completed_order(driver, buyer_ctx)
    if not buyer_ctx["return_submitted"]:
        _login_buyer_clean(driver, buyer_ctx)
        chk = CheckoutReturnPage(driver)
        chk.open_latest_order_detail()
        chk.click_return_on_order_detail()
        comment_boxes = driver.find_elements(By.ID, "input-comment")
        if comment_boxes:
            comment_boxes[0].clear()
            comment_boxes[0].send_keys(DEFAULT_RETURN_COMMENT)
        chk.submit_return_request(select_reason=True, mark_opened=True)
        assert chk.is_return_submitted_success()
        buyer_ctx["return_submitted"] = True


def _clear_all_return_inputs(driver):
    for el_id in [
        "input-firstname",
        "input-lastname",
        "input-email",
        "input-telephone",
        "input-order-id",
        "input-product",
        "input-model",
    ]:
        for el in driver.find_elements(By.ID, el_id):
            el.clear()
    driver.execute_script(
        "document.querySelectorAll(\"input[name='return_reason_id']\").forEach(r => r.checked = false);"
    )


def _fill_all_return_inputs(driver, buyer_ctx, order_id, order_date_str):
    data = {
        "input-firstname": "Minh",
        "input-lastname": "Nguyen",
        "input-email": f"dt05_ret_{int(time.time() * 1000)}@example.com",
        "input-telephone": buyer_ctx["telephone"],
        "input-order-id": order_id,
        "input-date-ordered": order_date_str,
        "input-product": PRODUCT_IN_STOCK_NAME,
        "input-model": PRODUCT_IN_STOCK_CODE,
        "input-quantity": "1",
    }
    for el_id, val in data.items():
        el = driver.find_element(By.ID, el_id)
        if el_id == "input-date-ordered":
            driver.execute_script("arguments[0].value = arguments[1];", el, val)
        else:
            el.clear()
            el.send_keys(val)


# ==============================================================================
# YC-21 (DT05-61): Chặn giỏ rỗng, vượt số lượng & giữ giỏ khi Guest Login
# ==============================================================================
def test_tc75_checkout_blocked_when_cart_empty(driver):
    """TC-75 [BVA - Negative]: Chặn vào trang Checkout khi giỏ hàng rỗng (0 sản phẩm)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    header_cart = ProductPage(driver).get_header_cart_text()
    assert "0 item(s)" in header_cart and "$0.00" in header_cart

    # Thao tác người dùng: bấm liên kết Checkout trên thanh menu đầu trang
    wait = WebDriverWait(driver, 10)
    checkout_links = driver.find_elements(By.CSS_SELECTOR, "a[title='Checkout']")
    if checkout_links:
        checkout_links[0].click()
    else:
        CheckoutReturnPage(driver).open_checkout()

    wait.until(EC.presence_of_element_located((By.ID, "content")))
    content_txt = cart.get_content_text()
    assert "Your shopping cart is empty!" in content_txt
    assert not _is_displayed(driver, By.ID, "accordion"), "Không được mở biểu mẫu thanh toán khi giỏ hàng rỗng!"


def test_tc76_checkout_blocked_when_item_out_of_stock(driver):
    """TC-76 [EP - Negative]: Chặn Checkout khi giỏ hàng chứa SP hết hàng/vượt số lượng (***)."""
    cart = CartPage(driver)
    cart.clear_cart_completely()
    prod = ProductPage(driver)
    prod.ensure_usd()
    prod.open_product(PRODUCT_OVERSTOCK_ID)
    prod.add_to_cart_with_qty(OVERSTOCK_QTY)

    cart.open_cart()
    assert "***" in cart.get_content_text(), "Cần có sản phẩm đánh dấu *** (hết hàng / vượt số lượng) trong giỏ!"

    # Thao tác người dùng: nhấn nút Checkout trực tiếp tại trang Shopping Cart
    btn_checkout = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "#content a.btn-primary[href*='checkout']"))
    )
    btn_checkout.click()

    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "content")))
    alert_txt = cart.get_danger_alert_text()
    assert "Products marked with *** are not available in the desired quantity or not in stock!" in alert_txt
    assert not _is_displayed(driver, By.ID, "accordion"), "Không được vào màn hình Checkout khi có SP ***!"
    cart.clear_cart_completely()


def test_tc77_guest_cart_preserved_after_step1_login(driver, buyer_ctx):
    """TC-77 [Chuyển đổi trạng thái - Positive]: Giữ nguyên giỏ hàng (2 SP) khi khách vãng lai đăng nhập ở bước 1."""
    _ensure_buyer_with_address(driver, buyer_ctx)
    _prepare_guest_cart(driver, qty=2)

    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.login_at_step1_returning_customer(buyer_ctx["email"], buyer_ctx["password"])

    assert "2 item(s)" in ProductPage(driver).get_header_cart_text()
    # Mở thẳng bước 2 (Billing Details) kèm danh sách địa chỉ đã lưu
    saved_addr_els = driver.find_elements(By.CSS_SELECTOR, "#payment-existing, select[name='address_id']")
    assert any(el.is_displayed() for el in saved_addr_els), "Cần hiển thị danh sách địa chỉ đã lưu ở bước 2!"


# ==============================================================================
# YC-22 (DT05-62): Xác thực biên Địa chỉ mới & cập nhật Region / State
# ==============================================================================
def test_tc78_checkout_step2_new_address_all_required_empty(driver):
    """TC-78 [EP - Negative]: Để trống tất cả trường bắt buộc (*) ở biểu mẫu địa chỉ mới Checkout."""
    _prepare_guest_cart(driver, qty=1)
    chk = CheckoutReturnPage(driver)
    _open_guest_step2_billing(driver, chk)

    # Đảm bảo toàn bộ ô bắt buộc đều trống
    _fill_guest_billing_form(
        driver, chk.wait,
        firstname="", lastname="", email="", telephone="",
        address1="", city="", postcode="", country=None,
    )
    errs = _click_guest_continue_and_collect_errors(driver, chk.wait)

    assert not _is_displayed(driver, *CheckoutReturnLocators.PANEL_STEP3)
    assert "First Name must be between 1 and 32 characters!" in errs
    assert "Last Name must be between 1 and 32 characters!" in errs
    assert "e-mail address does not appear to be valid!" in errs.lower()
    assert "Telephone must be between 3 and 32 characters!" in errs
    assert "Address 1 must be between 3 and 128 characters!" in errs
    assert "City must be between 2 and 128 characters!" in errs
    assert "Please select a region / state!" in errs


def test_tc79_checkout_step2_name_upper_boundary_33_chars(driver):
    """TC-79 [BVA - Negative]: Nhập First Name hoặc Last Name vượt biên trên (33 ký tự) ở Checkout."""
    _prepare_guest_cart(driver, qty=1)
    chk = CheckoutReturnPage(driver)
    _open_guest_step2_billing(driver, chk)

    over_33 = "AAAAAAAAAABBBBBBBBBBCCCCCCCCCCDDD"
    assert len(over_33) == 33
    ts = int(time.time() * 1000)

    # Kiểm tra First Name = 33 ký tự
    _fill_guest_billing_form(
        driver, chk.wait,
        firstname=over_33, lastname="Nguyen",
        email=f"dt05tc79_{ts}@example.com",
    )
    errs_fn = _click_guest_continue_and_collect_errors(driver, chk.wait)
    assert not _is_displayed(driver, *CheckoutReturnLocators.PANEL_STEP3)
    assert "First Name must be between 1 and 32 characters!" in errs_fn

    # Kiểm tra thêm Last Name = 33 ký tự
    _fill_guest_billing_form(
        driver, chk.wait,
        firstname="Minh", lastname=over_33,
        email=f"dt05tc79b_{ts}@example.com",
    )
    errs_ln = _click_guest_continue_and_collect_errors(driver, chk.wait)
    assert not _is_displayed(driver, *CheckoutReturnLocators.PANEL_STEP3)
    assert "Last Name must be between 1 and 32 characters!" in errs_ln


def test_tc80_checkout_step2_telephone_lower_boundary_2_chars(driver):
    """TC-80 [BVA - Negative]: Nhập Telephone dưới biên dưới ('12') ở bước Billing Details."""
    _prepare_guest_cart(driver, qty=1)
    chk = CheckoutReturnPage(driver)
    _open_guest_step2_billing(driver, chk)

    ts = int(time.time() * 1000)
    _fill_guest_billing_form(
        driver, chk.wait,
        firstname="Minh", lastname="Nguyen",
        email=f"dt05tc80_{ts}@example.com",
        telephone="12",
    )
    errs = _click_guest_continue_and_collect_errors(driver, chk.wait)
    assert not _is_displayed(driver, *CheckoutReturnLocators.PANEL_STEP3)
    assert "Telephone must be between 3 and 32 characters!" in errs


def test_tc81_checkout_step2_address1_lower_boundary_2_chars(driver, buyer_ctx):
    """TC-81 [BVA - Negative]: Nhập Address 1 dưới biên dưới ('AB') ở biểu mẫu địa chỉ mới."""
    _prepare_logged_in_cart(driver, buyer_ctx, qty=1)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.submit_new_billing_address(addr1="AB")
    assert not _is_displayed(driver, *CheckoutReturnLocators.PANEL_STEP3)
    assert "Address 1 must be between 3 and 128 characters!" in chk.get_step2_errors()


def test_tc82_checkout_step2_change_country_uk_to_us_updates_region(driver, buyer_ctx):
    """TC-82 [Bảng quyết định - Positive]: Đổi Country ('United Kingdom' sang 'United States') cập nhật Region / State."""
    _prepare_logged_in_cart(driver, buyer_ctx, qty=1)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.select_new_billing_address_mode()

    # Đánh dấu trang hiện tại để kiểm chứng không bị tải lại cả trang khi đổi quốc gia
    driver.execute_script("window.__noFullReloadSentinel = true;")

    country_sel = Select(driver.find_element(*CheckoutReturnLocators.PAY_COUNTRY))
    country_sel.select_by_visible_text("United Kingdom")
    chk.wait.until(
        lambda d: len(Select(d.find_element(*CheckoutReturnLocators.PAY_ZONE)).options) > 1
    )
    uk_zones = [o.text.strip() for o in Select(driver.find_element(*CheckoutReturnLocators.PAY_ZONE)).options]

    country_sel.select_by_visible_text("United States")
    us_matched = chk.wait.until(ZoneOptionsLoaded(CheckoutReturnLocators.PAY_ZONE, "California"))
    us_zones = [o.text.strip() for o in Select(driver.find_element(*CheckoutReturnLocators.PAY_ZONE)).options]

    assert "California" in us_matched
    assert "Alabama" in us_zones and "Texas" in us_zones
    assert us_zones != uk_zones
    assert driver.execute_script("return window.__noFullReloadSentinel === true;"), (
        "Trang bị tải lại toàn bộ khi đổi Country!"
    )


# ==============================================================================
# YC-23 (DT05-63): Chọn Vận chuyển, bắt buộc Terms & sửa lại bước trước
# ==============================================================================
def test_tc83_checkout_step4_flat_shipping_and_comment(driver, buyer_ctx):
    """TC-83 [Use Case - Positive]: Chọn vận chuyển 'Flat Shipping Rate' kèm ghi chú ('Giao giờ hành chính')."""
    _prepare_logged_in_cart(driver, buyer_ctx, qty=1)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()

    flat_radios = driver.find_elements(By.CSS_SELECTOR, "#collapse-shipping-method input[value='flat.flat']")
    if flat_radios:
        flat_radios[0].click()
    chk.complete_step4_delivery_method(DEFAULT_ORDER_COMMENT)
    assert driver.find_element(*CheckoutReturnLocators.PANEL_STEP5).is_displayed()


def test_tc84_checkout_step5_block_without_terms_agreement(driver, buyer_ctx):
    """TC-84 [Bảng quyết định - Negative]: Không tích chọn đồng ý 'Terms & Conditions' ở bước Payment Method."""
    _prepare_logged_in_cart(driver, buyer_ctx, qty=1)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method(DEFAULT_ORDER_COMMENT)

    cod_radios = driver.find_elements(By.CSS_SELECTOR, "#collapse-payment-method input[value='cod']")
    if cod_radios:
        cod_radios[0].click()
    chk.submit_step5_payment_method(agree_terms=False)
    assert not _is_displayed(driver, *CheckoutReturnLocators.PANEL_STEP6)
    assert "You must agree to the Terms & Conditions!" in chk.get_step5_alert_text()


def test_tc85_checkout_step5_open_terms_popup_agree_and_cod(driver, buyer_ctx):
    """TC-85 [Use Case - Positive]: Mở cửa sổ 'Terms & Conditions', tích đồng ý & chọn 'Cash On Delivery'."""
    _prepare_logged_in_cart(driver, buyer_ctx, qty=1)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method(DEFAULT_ORDER_COMMENT)

    driver.execute_script("window.__noFullReloadStep5 = true;")

    # Mở cửa sổ điều khoản Terms & Conditions và đóng lại
    terms_link = chk.wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "#collapse-payment-method a.agree"))
    )
    terms_link.click()
    modal = chk.wait.until(EC.visibility_of_element_located((By.ID, "modal-agree")))
    assert len(modal.text.strip()) > 0, "Cửa sổ Terms & Conditions phải có nội dung hiển thị!"
    close_btn = modal.find_element(By.CSS_SELECTOR, "button.close")
    close_btn.click()
    chk.wait.until(EC.invisibility_of_element_located((By.ID, "modal-agree")))

    assert driver.execute_script("return window.__noFullReloadStep5 === true;"), (
        "Mở/đóng cửa sổ Terms & Conditions không được tải lại cả trang!"
    )

    cod_radios = driver.find_elements(By.CSS_SELECTOR, "#collapse-payment-method input[value='cod']")
    if cod_radios:
        cod_radios[0].click()
    chk.submit_step5_payment_method(agree_terms=True)
    assert driver.find_element(*CheckoutReturnLocators.PANEL_STEP6).is_displayed()


def test_tc86_checkout_reopen_step4_edit_comment_keeps_data(driver, buyer_ctx):
    """TC-86 [Chuyển đổi trạng thái - Positive]: Mở lại bước Delivery Method từ bước 6 để sửa ghi chú không mất dữ liệu."""
    _prepare_logged_in_cart(driver, buyer_ctx, qty=1)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method(DEFAULT_ORDER_COMMENT)
    chk.submit_step5_payment_method(agree_terms=True)

    chk.reopen_step4_from_accordion_and_update_comment(UPDATED_ORDER_COMMENT)
    assert driver.find_element(*CheckoutReturnLocators.PANEL_STEP6).is_displayed()

    tbl_txt = chk.get_step6_confirm_table_text()
    assert PRODUCT_IN_STOCK_NAME in tbl_txt, "Không được mất thông tin sản phẩm sau khi sửa bước 4!"
    comment_val = driver.find_element(
        By.CSS_SELECTOR, "#collapse-shipping-method textarea[name='comment']"
    ).get_attribute("value")
    assert UPDATED_ORDER_COMMENT in comment_val, f"Ghi chú chưa cập nhật thành '{UPDATED_ORDER_COMMENT}'!"


# ==============================================================================
# YC-24 (DT05-64): Tổng tiền Confirm Order, đặt hàng, dọn giỏ & chặn nút Back
# ==============================================================================
def test_tc87_checkout_step6_verify_total_formula(driver, buyer_ctx):
    """TC-87 [Use Case - Positive]: Kiểm tra tổng tiền đơn hàng ở bước 6 (Total = SP + phí ship + thuế)."""
    _prepare_logged_in_cart(driver, buyer_ctx, qty=1)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method(DEFAULT_ORDER_COMMENT)
    chk.submit_step5_payment_method(agree_terms=True)

    breakdown = _get_step6_totals_breakdown(driver)
    assert len(breakdown) >= 2, f"Bảng tổng tiền bước 6 thiếu dòng: {breakdown}"

    total_rows = [b for b in breakdown if b[0].strip().lower() == "total"]
    other_rows = [b for b in breakdown if b[0].strip().lower() != "total"]
    assert len(total_rows) == 1, f"Không xác định duy nhất dòng Total: {breakdown}"

    expected_total = sum((amt for _, _, amt in other_rows), Decimal("0.00")).quantize(Decimal("0.01"))
    actual_total = total_rows[0][2]
    assert actual_total == expected_total, (
        f"Tổng tiền lệch! Chi tiết={other_rows}, Tính toán={expected_total}, Hiển thị Total={actual_total}"
    )


def test_tc88_checkout_confirm_order_success(driver, buyer_ctx):
    """TC-88 [Use Case - Positive]: Hoàn tất đặt hàng thành công khi nhấn 'Confirm Order'."""
    _prepare_logged_in_cart(driver, buyer_ctx, qty=1)
    chk = CheckoutReturnPage(driver)
    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method(DEFAULT_ORDER_COMMENT)
    chk.submit_step5_payment_method(agree_terms=True)

    for lbl, raw_txt, _ in _get_step6_totals_breakdown(driver):
        if lbl.strip().lower() == "total":
            buyer_ctx["order_total"] = raw_txt
            break
    buyer_ctx["order_comment"] = DEFAULT_ORDER_COMMENT

    chk.click_confirm_order()
    buyer_ctx["order_placed"] = True
    assert "Your order has been placed!" in driver.find_element(By.ID, "content").text
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-88-L2.png"))


def test_tc89_cart_empty_after_order_placed(driver, buyer_ctx):
    """TC-89 [Chuyển đổi trạng thái - Positive]: Kiểm tra giỏ hàng về rỗng ('0 item(s) - $0.00') sau khi đặt hàng."""
    _ensure_completed_order(driver, buyer_ctx)
    header_cart = ProductPage(driver).get_header_cart_text()
    assert "0 item(s) - $0.00" in header_cart

    # Mở hộp giỏ hàng góc phải trên kiểm tra không còn sản phẩm đã đặt
    driver.find_element(By.CSS_SELECTOR, "#cart > button").click()
    dropdown = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "#cart ul.dropdown-menu"))
    )
    assert "Your shopping cart is empty!" in dropdown.text
    assert PRODUCT_IN_STOCK_NAME not in dropdown.text


def test_tc90_browser_back_after_order_blocks_duplicate(driver, buyer_ctx):
    """TC-90 [Chuyển đổi trạng thái - Negative]: Nhấn nút Back sau khi đặt hàng — chặn tạo đơn trùng & mở lại giỏ cũ."""
    _prepare_logged_in_cart(driver, buyer_ctx, qty=1)
    chk = CheckoutReturnPage(driver)
    orders_before = _count_order_history_rows(driver, chk.wait)

    chk.open_checkout()
    chk.use_existing_billing_and_delivery_addresses()
    chk.complete_step4_delivery_method(DEFAULT_ORDER_COMMENT)
    chk.submit_step5_payment_method(agree_terms=True)
    chk.click_confirm_order()
    buyer_ctx["order_placed"] = True
    assert "Your order has been placed!" in driver.find_element(By.ID, "content").text

    # Thao tác người dùng: nhấn nút Back trên trình duyệt ngay sau khi đặt hàng
    driver.back()
    time.sleep(0.6)
    confirm_btns = [b for b in driver.find_elements(By.ID, "button-confirm") if b.is_displayed()]
    if confirm_btns:
        confirm_btns[0].click()
        time.sleep(0.8)
    else:
        driver.refresh()
    chk.wait.until(EC.presence_of_element_located((By.ID, "content")))

    assert "0 item(s)" in ProductPage(driver).get_header_cart_text()
    if _is_displayed(driver, By.ID, "content"):
        assert "Your shopping cart is empty!" in driver.find_element(By.ID, "content").text

    orders_after = _count_order_history_rows(driver, chk.wait)
    assert orders_after == orders_before + 1, (
        f"Phát hiện đơn hàng trùng lặp sau khi nhấn Back! Trước={orders_before}, Sau={orders_after}"
    )


# ==============================================================================
# YC-25 (DT05-65): Tra cứu Order History, chi tiết hóa đơn & đặt lại
# ==============================================================================
def test_tc91_order_history_shows_latest_order(driver, buyer_ctx):
    """TC-91 [Use Case - Positive]: Tra cứu danh sách Order History hiển thị đúng đơn hàng vừa đặt."""
    _ensure_completed_order(driver, buyer_ctx)
    _login_buyer_clean(driver, buyer_ctx)

    chk = CheckoutReturnPage(driver)
    latest = chk.get_latest_order_row_from_history()
    order_id = latest["order_id"].lstrip("#").strip()
    assert order_id != ""
    buyer_ctx["order_id"] = order_id

    assert latest["status"] == "Pending"
    if buyer_ctx["order_total"]:
        assert buyer_ctx["order_total"] in latest["total"]
    # Kiểm tra có nút xem chi tiết (View) ở dòng mới nhất
    first_row = driver.find_element(By.CSS_SELECTOR, "#content table tbody tr")
    assert first_row.find_elements(By.CSS_SELECTOR, "a[href*='account/order/info']")


def test_tc92_order_information_matches_checkout_data(driver, buyer_ctx):
    """TC-92 [Use Case - Positive]: Xem chi tiết hóa đơn (Order Information) khớp SP, địa chỉ & tổng tiền."""
    _ensure_completed_order(driver, buyer_ctx)
    _login_buyer_clean(driver, buyer_ctx)

    info_txt = CheckoutReturnPage(driver).open_latest_order_detail()
    assert buyer_ctx["address1"] in info_txt
    assert PRODUCT_IN_STOCK_NAME in info_txt
    assert "Flat Shipping Rate" in info_txt
    assert "Cash On Delivery" in info_txt
    assert buyer_ctx["order_comment"] in info_txt
    if buyer_ctx["order_total"]:
        assert buyer_ctx["order_total"] in info_txt


def test_tc93_reorder_product_from_order_detail(driver, buyer_ctx):
    """TC-93 [Use Case - Positive]: Nhấn nút 'Reorder' từ chi tiết đơn hàng để đặt lại sản phẩm vào giỏ."""
    _ensure_completed_order(driver, buyer_ctx)
    _login_buyer_clean(driver, buyer_ctx)

    cart = CartPage(driver)
    cart.clear_cart_completely()
    chk = CheckoutReturnPage(driver)
    chk.open_latest_order_detail()
    chk.click_reorder_on_order_detail()

    alerts = driver.find_elements(By.CSS_SELECTOR, ".alert-success")
    assert any("shopping cart" in a.text.lower() for a in alerts), "Cần hiển thị thông báo đã thêm lại SP vào giỏ!"

    cart.open_cart()
    rows = cart.get_cart_table_rows_data()
    assert len(rows) >= 1 and PRODUCT_IN_STOCK_NAME in rows[0]["name"]
    cart.clear_cart_completely()


# ==============================================================================
# YC-26 (DT05-66): Tự điền thông tin, gửi phiếu & tra cứu Đổi trả
# ==============================================================================
def test_tc94_return_form_prefilled_from_order_detail(driver, buyer_ctx):
    """TC-94 [Use Case - Positive]: Mở form Đổi trả từ chi tiết đơn kiểm tra tự điền thông tin & Order ID."""
    _ensure_completed_order(driver, buyer_ctx)
    _login_buyer_clean(driver, buyer_ctx)

    chk = CheckoutReturnPage(driver)
    chk.open_latest_order_detail()
    chk.click_return_on_order_detail()

    vals = chk.get_prefilled_return_values()
    assert vals["order_id"] != ""
    if buyer_ctx["order_id"]:
        assert vals["order_id"] == buyer_ctx["order_id"]
    assert PRODUCT_IN_STOCK_NAME in vals["product"]

    # Đối chiếu thêm các ô thông tin khách hàng, ngày đặt, mã sản phẩm và số lượng
    assert driver.find_element(By.ID, "input-firstname").get_attribute("value") == buyer_ctx["firstname"]
    assert driver.find_element(By.ID, "input-lastname").get_attribute("value") == buyer_ctx["lastname"]
    assert driver.find_element(By.ID, "input-email").get_attribute("value") == buyer_ctx["email"]
    assert driver.find_element(By.ID, "input-telephone").get_attribute("value") == buyer_ctx["telephone"]
    assert driver.find_element(By.ID, "input-date-ordered").get_attribute("value") != ""
    assert driver.find_element(By.ID, "input-model").get_attribute("value") == PRODUCT_IN_STOCK_CODE
    assert driver.find_element(By.ID, "input-quantity").get_attribute("value") == "1"


def test_tc95_return_submit_valid_request(driver, buyer_ctx):
    """TC-95 [Use Case - Positive]: Gửi phiếu Đổi trả (Return) hợp lệ thành công."""
    _ensure_completed_order(driver, buyer_ctx)
    _login_buyer_clean(driver, buyer_ctx)

    chk = CheckoutReturnPage(driver)
    chk.open_latest_order_detail()
    chk.click_return_on_order_detail()

    comment_el = driver.find_element(By.ID, "input-comment")
    comment_el.clear()
    comment_el.send_keys(DEFAULT_RETURN_COMMENT)

    chk.submit_return_request(select_reason=True, mark_opened=True)
    assert chk.is_return_submitted_success()
    assert "Thank you for submitting your return request" in driver.find_element(By.ID, "content").text
    buyer_ctx["return_submitted"] = True
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-95-L2.png"))


def test_tc96_return_requests_history_and_detail(driver, buyer_ctx):
    """TC-96 [Use Case - Positive]: Tra cứu phiếu Đổi trả vừa gửi trong danh sách Product Returns."""
    _ensure_submitted_return(driver, buyer_ctx)
    _login_buyer_clean(driver, buyer_ctx)

    wait = WebDriverWait(driver, 10)
    _open_my_account_menu_item(driver, wait, "Returns")
    wait.until(EC.presence_of_element_located((By.ID, "content")))

    list_txt = driver.find_element(By.ID, "content").text
    assert "Awaiting Products" in list_txt
    if buyer_ctx["order_id"]:
        assert buyer_ctx["order_id"] in list_txt

    # Mở xem chi tiết phiếu đổi trả mới nhất
    view_btn = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "#content table tbody tr a[href*='account/return/info']"))
    )
    view_btn.click()
    wait.until(EC.presence_of_element_located((By.ID, "content")))
    detail_txt = driver.find_element(By.ID, "content").text
    assert PRODUCT_IN_STOCK_NAME in detail_txt
    if buyer_ctx["order_id"]:
        assert buyer_ctx["order_id"] in detail_txt
    # Lưu ý: thêm assert DEFAULT_RETURN_COMMENT in detail_txt nếu submit_return_request() không ghi đè #input-comment


# ==============================================================================
# YC-27 (DT05-67): Chặn thiếu trường bắt buộc, thiếu Lý do & ngày tương lai
# ==============================================================================
def test_tc97_return_block_all_empty_required_fields(driver):
    """TC-97 [EP - Negative]: Để trống các trường bắt buộc (*) khi gửi phiếu Đổi trả."""
    acc = AccountPage(driver)
    acc.ensure_logged_out()

    # Mở biểu mẫu Product Returns từ mục Returns ở cuối trang
    wait = WebDriverWait(driver, 10)
    footer_returns = driver.find_elements(By.CSS_SELECTOR, "footer a[href*='account/return/add']")
    if footer_returns:
        footer_returns[0].click()
    else:
        driver.get(CheckoutReturnPage.RETURN_ADD_URL)

    wait.until(EC.visibility_of_element_located((By.ID, "input-order-id")))
    _clear_all_return_inputs(driver)

    chk = CheckoutReturnPage(driver)
    chk.submit_return_request(select_reason=False)

    assert not chk.is_return_submitted_success()
    errs = chk.get_return_field_errors()
    assert "First Name must be between 1 and 32 characters!" in errs
    assert "Last Name must be between 1 and 32 characters!" in errs
    assert "e-mail address does not appear to be valid!" in errs.lower()
    assert "Telephone must be between 3 and 32 characters!" in errs
    assert "Order ID required!" in errs
    assert "Product Name must be greater than 3 and less than 255 characters!" in errs
    assert "Product Model must be greater than 3 and less than 64 characters!" in errs
    assert "You must select a return product reason!" in errs


def test_tc98_return_block_missing_reason_selection(driver, buyer_ctx):
    """TC-98 [Bảng quyết định - Negative]: Không chọn Reason for Return (thiếu Lý do đổi trả) khi gửi phiếu."""
    _ensure_completed_order(driver, buyer_ctx)
    _login_buyer_clean(driver, buyer_ctx)

    chk = CheckoutReturnPage(driver)
    if not buyer_ctx["order_id"]:
        latest = chk.get_latest_order_row_from_history()
        buyer_ctx["order_id"] = latest["order_id"].lstrip("#").strip()

    driver.get(CheckoutReturnPage.RETURN_ADD_URL)
    chk.wait.until(EC.visibility_of_element_located((By.ID, "input-order-id")))
    today_iso = datetime.now().strftime("%Y-%m-%d")
    _fill_all_return_inputs(driver, buyer_ctx, buyer_ctx["order_id"], today_iso)

    chk.submit_return_request(select_reason=False)
    assert not chk.is_return_submitted_success()
    assert "You must select a return product reason!" in chk.get_return_field_errors()


def test_tc99_return_reject_future_order_date(driver, buyer_ctx):
    """
    TC-99 [BVA - Negative]: Chọn Order Date là ngày ở tương lai khi gửi phiếu Đổi trả.
    Với ngày lập 20/12/2026, ngày tương lai +5 ngày tương ứng 2026-12-25.
    Nếu trang demo vẫn gửi thành công, script lưu anh/BUG-07.png và đánh dấu Failed gắn DT05-67.
    """
    _ensure_completed_order(driver, buyer_ctx)
    _login_buyer_clean(driver, buyer_ctx)

    chk = CheckoutReturnPage(driver)
    if not buyer_ctx["order_id"]:
        latest = chk.get_latest_order_row_from_history()
        buyer_ctx["order_id"] = latest["order_id"].lstrip("#").strip()

    future_date = (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d")
    driver.get(CheckoutReturnPage.RETURN_ADD_URL)
    chk.wait.until(EC.visibility_of_element_located((By.ID, "input-order-id")))
    _fill_all_return_inputs(driver, buyer_ctx, buyer_ctx["order_id"], future_date)

    chk.submit_return_request(select_reason=True, override_date=future_date)
    if chk.is_return_submitted_success():
        driver.save_screenshot(os.path.join(ANH_DIR, "BUG-07.png"))
    assert not chk.is_return_submitted_success(), (
        f"BUG-07 (DT05-67): Form Đổi trả chấp nhận Order Date ở tương lai '{future_date}' mà không báo lỗi!"
    )
