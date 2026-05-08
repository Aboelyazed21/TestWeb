import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def wait_and_click(self, locator):
        element = self.wait.until(EC.element_to_be_clickable(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        element.click()

    def wait_and_type(self, locator, text):
        element = self.wait.until(EC.visibility_of_element_located(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        element.clear()
        element.send_keys(text)

    def get_text(self, locator):
        element = self.wait.until(EC.visibility_of_element_located(locator))
        return element.text

class LoginPage(BasePage):
    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")

    def login(self, username, password):
        self.wait_and_type(self.USERNAME_INPUT, username)
        self.wait_and_type(self.PASSWORD_INPUT, password)
        self.wait_and_click(self.LOGIN_BUTTON)

class InventoryPage(BasePage):
    PAGE_TITLE = (By.CLASS_NAME, "title")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    CART_LINK = (By.CLASS_NAME, "shopping_cart_link")

    def add_product_to_cart(self, product_id):
        add_btn_locator = (By.ID, f"add-to-cart-{product_id}")
        self.wait_and_click(add_btn_locator)

    def get_cart_item_count(self):
        return self.get_text(self.CART_BADGE)
        
    def go_to_cart(self):
        self.wait_and_click(self.CART_LINK)

class CheckoutPage(BasePage):
    CHECKOUT_BTN = (By.ID, "checkout")
    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE_BTN = (By.ID, "continue")
    FINISH_BTN = (By.ID, "finish")
    SUCCESS_MSG = (By.CLASS_NAME, "complete-header")

    def start_checkout(self):
        self.wait_and_click(self.CHECKOUT_BTN)

    def fill_shipping_info(self, fname, lname, postal):
        self.wait_and_type(self.FIRST_NAME, fname)
        self.wait_and_type(self.LAST_NAME, lname)
        self.wait_and_type(self.POSTAL_CODE, postal)
        self.wait_and_click(self.CONTINUE_BTN)

    def finish_order(self):
        self.wait_and_click(self.FINISH_BTN)
        return self.get_text(self.SUCCESS_MSG)

# ==========================================
# إعدادات Pytest الاحترافية (Fixtures)
# ==========================================
@pytest.fixture
def setup_browser():
    """هذه الدالة تفتح المتصفح قبل الاختبار، وتغلقه تلقائياً بعد الانتهاء"""
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.maximize_window()
    yield driver  
    driver.quit()

def test_end_to_end_purchase(setup_browser):
    """السيناريو الفعلي للاختبار"""
    driver = setup_browser
    driver.get("https://www.saucedemo.com/")
    
    login_page = LoginPage(driver)
    login_page.login("standard_user", "secret_sauce")

    inventory_page = InventoryPage(driver)
    assert "Products" in inventory_page.get_text(InventoryPage.PAGE_TITLE)
    
    inventory_page.add_product_to_cart("sauce-labs-backpack")
    inventory_page.add_product_to_cart("sauce-labs-bike-light")
    assert inventory_page.get_cart_item_count() == "2"
    
    inventory_page.go_to_cart()
    checkout_page = CheckoutPage(driver)
    checkout_page.start_checkout()

    checkout_page.fill_shipping_info("Zoz", "QA", "12345")

   
    success_message = checkout_page.finish_order()
    assert "Thank you for your order!" in success_message

# ==========================================
# 
# ==========================================
if __name__ == "__main__":
    import pytest
    pytest.main(["TestingUrl.py", "--html=report.html", "--self-contained-html"])