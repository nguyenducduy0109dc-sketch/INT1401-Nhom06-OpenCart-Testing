# -*- coding: utf-8 -*-
"""
Bộ lớp định vị phần tử (Locators) chuẩn Mục 6.4 tài liệu selenium-python.readthedocs.io (Tuần 11)
kết hợp đầy đủ 8 chiến lược định vị Tuần 6 - W3 (By.ID, By.NAME, By.XPATH, By.LINK_TEXT,
By.PARTIAL_LINK_TEXT, By.TAG_NAME, By.CLASS_NAME, By.CSS_SELECTOR) cho Cụm 1, Cụm 4 và Cụm 5.
"""
from selenium.webdriver.common.by import By


class HomeAndHeaderLocators:
    LOGO = (By.ID, "logo")
    SEARCH_INPUT = (By.NAME, "search")
    CART_BUTTON = (By.CSS_SELECTOR, "#cart > button")
    CART_TOTAL_SPAN = (By.ID, "cart-total")
    MINI_CART_REMOVE_BTNS = (By.XPATH, "//div[@id='cart']//button[@title='Remove']")
    FEATURED_CARDS = (By.CLASS_NAME, "product-layout")
    TOP_CHECKOUT_LINK = (By.PARTIAL_LINK_TEXT, "Checkout")

    # Tiền tệ (Currency - Cụm 5)
    CURRENCY_BTN = (By.CSS_SELECTOR, "#form-currency button.dropdown-toggle")
    CURRENCY_EUR = (By.NAME, "EUR")
    CURRENCY_GBP = (By.NAME, "GBP")
    CURRENCY_USD = (By.NAME, "USD")


class ProductPageLocators:
    QTY_INPUT = (By.ID, "input-quantity")
    ADD_TO_CART_BTN = (By.ID, "button-cart")
    REQUIRED_SELECT_OPTIONS = (By.CSS_SELECTOR, "#product select.form-control")
    ALERT_SUCCESS = (By.CSS_SELECTOR, "div.alert.alert-success")
    FIELD_DANGER = (By.CLASS_NAME, "text-danger")


class CartPageLocators:
    CONTENT_DIV = (By.ID, "content")
    CART_FORM_TABLE = (By.CSS_SELECTOR, "#content form table.table-bordered")
    QTY_INPUTS = (By.CSS_SELECTOR, "#content form input[name^='quantity']")
    UPDATE_BTNS = (By.XPATH, "//div[@id='content']//form//button[@data-original-title='Update' or @title='Update']")
    REMOVE_BTNS = (By.XPATH, "//div[@id='content']//form//button[@data-original-title='Remove' or @title='Remove']")
    CHECKOUT_PRIMARY_LINK = (By.LINK_TEXT, "Checkout")

    COUPON_TOGGLE = (By.PARTIAL_LINK_TEXT, "Use Coupon Code")
    COUPON_INPUT = (By.ID, "input-coupon")
    APPLY_COUPON_BTN = (By.ID, "button-coupon")

    SHIPPING_TOGGLE = (By.PARTIAL_LINK_TEXT, "Estimate Shipping")
    COUNTRY_SELECT = (By.ID, "input-country")
    ZONE_SELECT = (By.ID, "input-zone")
    POSTCODE_INPUT = (By.ID, "input-postcode")
    GET_QUOTES_BTN = (By.ID, "button-quote")
    SHIPPING_MODAL = (By.ID, "modal-shipping")
    FLAT_RATE_RADIO = (By.NAME, "shipping_method")
    APPLY_SHIPPING_BTN = (By.ID, "button-shipping")

    TOTALS_TABLES = (By.CSS_SELECTOR, "#content div.row table.table-bordered")
    ALERT_SUCCESS = (By.CSS_SELECTOR, "div.alert.alert-success")
    ALERT_DANGER = (By.CSS_SELECTOR, "div.alert.alert-danger, div.alert.alert-warning")


class VoucherPageLocators:
    TO_NAME = (By.ID, "input-to-name")
    TO_EMAIL = (By.ID, "input-to-email")
    FROM_NAME = (By.ID, "input-from-name")
    FROM_EMAIL = (By.ID, "input-from-email")
    THEME_BIRTHDAY_RADIO = (By.XPATH, "//input[@name='voucher_theme_id' and @value='7']")
    MESSAGE_AREA = (By.ID, "input-message")
    AMOUNT_INPUT = (By.ID, "input-amount")
    AGREE_CHECKBOX = (By.NAME, "agree")
    CONTINUE_BTN = (By.XPATH, "//input[@type='submit' and @value='Continue']")
    FIELD_DANGER = (By.CLASS_NAME, "text-danger")
    ALERT_DANGER = (By.CSS_SELECTOR, "div.alert.alert-danger, div.alert.alert-warning")


class CheckoutReturnLocators:
    PANEL_STEP1 = (By.ID, "collapse-checkout-option")
    LOGIN_EMAIL = (By.ID, "input-email")
    LOGIN_PASS = (By.ID, "input-password")
    BTN_LOGIN = (By.ID, "button-login")

    PANEL_STEP2 = (By.ID, "collapse-payment-address")
    RADIO_PAY_EXISTING = (By.XPATH, "//input[@name='payment_address' and @value='existing']")
    RADIO_PAY_NEW = (By.XPATH, "//input[@name='payment_address' and @value='new']")
    PAY_FIRSTNAME = (By.ID, "input-payment-firstname")
    PAY_LASTNAME = (By.ID, "input-payment-lastname")
    PAY_ADDR1 = (By.ID, "input-payment-address-1")
    PAY_CITY = (By.ID, "input-payment-city")
    PAY_POSTCODE = (By.ID, "input-payment-postcode")
    PAY_COUNTRY = (By.ID, "input-payment-country")
    PAY_ZONE = (By.ID, "input-payment-zone")
    BTN_PAY_ADDR = (By.ID, "button-payment-address")

    PANEL_STEP3 = (By.ID, "collapse-shipping-address")
    RADIO_SHIP_EXISTING = (By.XPATH, "//input[@name='shipping_address' and @value='existing']")
    BTN_SHIP_ADDR = (By.ID, "button-shipping-address")

    ACCORDION_HEAD_STEP4 = (By.CSS_SELECTOR, "a[href='#collapse-shipping-method']")
    PANEL_STEP4 = (By.ID, "collapse-shipping-method")
    SHIP_COMMENT = (By.CSS_SELECTOR, "#collapse-shipping-method textarea[name='comment']")
    BTN_SHIP_METHOD = (By.ID, "button-shipping-method")

    PANEL_STEP5 = (By.ID, "collapse-payment-method")
    TERMS_AGREE_CB = (By.CSS_SELECTOR, "#collapse-payment-method input[name='agree']")
    BTN_PAY_METHOD = (By.ID, "button-payment-method")

    PANEL_STEP6 = (By.ID, "collapse-checkout-confirm")
    CONFIRM_TABLE = (By.CSS_SELECTOR, "#collapse-checkout-confirm table.table-bordered")
    BTN_CONFIRM_ORDER = (By.ID, "button-confirm")

    ORDER_HISTORY_TABLE = (By.CSS_SELECTOR, "#content table.table-bordered")
    VIEW_ORDER_BTNS = (By.CSS_SELECTOR, "a.btn.btn-info[data-original-title='View']")
    REORDER_BTNS = (By.CSS_SELECTOR, "a.btn.btn-primary[data-original-title='Reorder']")
    RETURN_ITEM_BTNS = (By.CSS_SELECTOR, "a.btn.btn-danger[data-original-title='Return']")

    RET_FIRSTNAME = (By.ID, "input-firstname")
    RET_LASTNAME = (By.ID, "input-lastname")
    RET_EMAIL = (By.ID, "input-email")
    RET_TELEPHONE = (By.ID, "input-telephone")
    RET_ORDER_ID = (By.ID, "input-order-id")
    RET_DATE_ORDERED = (By.ID, "input-date-ordered")
    RET_PRODUCT_NAME = (By.ID, "input-product")
    RET_PRODUCT_CODE = (By.ID, "input-model")
    RET_REASON_DOA_RADIO = (By.XPATH, "//input[@name='return_reason_id' and @value='1']")
    RET_OPENED_YES_RADIO = (By.XPATH, "//input[@name='opened' and @value='1']")
    RET_SUBMIT_BTN = (By.XPATH, "//input[@type='submit' and @value='Submit']")


class AffiliateCurrencyLocators:
    COMPANY_INPUT = (By.ID, "input-company")
    WEBSITE_INPUT = (By.ID, "input-website")
    TAX_INPUT = (By.ID, "input-tax")

    RADIO_CHEQUE = (By.XPATH, "//input[@name='payment' and @value='cheque']")
    RADIO_PAYPAL = (By.XPATH, "//input[@name='payment' and @value='paypal']")
    RADIO_BANK = (By.XPATH, "//input[@name='payment' and @value='bank']")

    CHEQUE_PAYEE_INPUT = (By.ID, "input-cheque")
    PAYPAL_EMAIL_INPUT = (By.ID, "input-paypal")
    BANK_NAME_INPUT = (By.ID, "input-bank-name")
    BANK_ACCOUNT_NAME_INPUT = (By.ID, "input-bank-account-name")
    BANK_ACCOUNT_NUM_INPUT = (By.ID, "input-bank-account-number")

    AGREE_ABOUT_US_CB = (By.NAME, "agree")
    CONTINUE_BTN = (By.XPATH, "//input[@type='submit' and @value='Continue']")

    TRACKING_CODE_INPUT = (By.ID, "input-code")
    GENERATOR_INPUT = (By.ID, "input-generator")
    TRACKING_LINK_AREA = (By.ID, "input-link")
