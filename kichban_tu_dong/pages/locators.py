from selenium.webdriver.common.by import By


class BaseLocators:
    LOGO = (By.ID, "logo")
    SEARCH_INPUT = (By.NAME, "search")
    CART_TOTAL_BTN = (By.ID, "cart-total")
    CART_DROPDOWN_BTN = (By.CSS_SELECTOR, "#cart > button")
    CURRENCY_FORM = (By.ID, "form-currency")
    CURRENCY_BTN = (By.CSS_SELECTOR, "#form-currency button.dropdown-toggle")
    USD_OPTION = (By.NAME, "USD")
    ALERT_SUCCESS = (By.CSS_SELECTOR, "div.alert-success")
    ALERT_DANGER = (By.CSS_SELECTOR, "div.alert-danger")


class ProductLocators:
    QTY_INPUT = (By.ID, "input-quantity")
    ADD_TO_CART_BTN = (By.ID, "button-cart")


class CartLocators:
    # Chi khoanh vung ben trong bang chinh #content form tbody (tranh trung nut Remove an tren Header #cart)
    CART_ROWS = (By.CSS_SELECTOR, "#content form tbody tr")
    QTY_INPUT_IN_ROW = (By.CSS_SELECTOR, "#content form tbody input[name^='quantity']")
    UPDATE_BTN_IN_ROW = (By.CSS_SELECTOR, "#content form tbody button[type='submit']")
    REMOVE_BTN_IN_ROW = (By.CSS_SELECTOR, "#content form tbody button.btn-danger")
    EMPTY_CONTENT = (By.ID, "content")

    # Accordion Coupon
    COUPON_ACCORDION = (By.CSS_SELECTOR, "a[href='#collapse-coupon']")
    COUPON_PANEL_OPEN = (By.CSS_SELECTOR, "#collapse-coupon.in, #collapse-coupon.show")
    COUPON_INPUT = (By.ID, "input-coupon")
    APPLY_COUPON_BTN = (By.ID, "button-coupon")

    # Accordion Shipping
    SHIPPING_ACCORDION = (By.CSS_SELECTOR, "a[href='#collapse-shipping']")
    COUNTRY_SELECT = (By.ID, "input-country")
    ZONE_SELECT = (By.ID, "input-zone")
    POSTCODE_INPUT = (By.ID, "input-postcode")
    GET_QUOTES_BTN = (By.ID, "button-quote")
    SHIPPING_RADIO = (By.NAME, "shipping_method")
    APPLY_SHIPPING_BTN = (By.ID, "button-shipping")


class VoucherLocators:
    TO_NAME = (By.ID, "input-to-name")
    TO_EMAIL = (By.ID, "input-to-email")
    FROM_NAME = (By.ID, "input-from-name")
    FROM_EMAIL = (By.ID, "input-from-email")
    THEME_ANY = (By.NAME, "voucher_theme_id")
    MESSAGE_INPUT = (By.ID, "input-message")
    AMOUNT_INPUT = (By.ID, "input-amount")
    AGREE_CHECKBOX = (By.NAME, "agree")
    CONTINUE_BTN = (By.CSS_SELECTOR, "input[type='submit'][value='Continue']")
    FIELD_ERROR_DANGER = (By.CSS_SELECTOR, "div.text-danger")
