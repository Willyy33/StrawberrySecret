import pytest
import time
import shutil
import csv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os
from selenium.common.exceptions import WebDriverException

# Function to load CSV data
def get_test_data():
    """Load test cases from CSV file."""
    CSV_PATH = os.path.join(os.path.dirname(__file__), "test_cases.csv")
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(f"CSV file not found: {CSV_PATH}")
    
    test_data = []
    try:
        with open(CSV_PATH, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for i, row in enumerate(reader, start=1): # i = test case number
                test_data.append((i, *row.values()))
    except Exception as e:
        raise Exception(f"Failed to read CSV file: {e}")
    
    return test_data

class TestMenuCalculation:
    @classmethod
    def setup_class(cls):
        """Initialize Firefox browser and setup directories."""
        # Setup Firefox
        options = FirefoxOptions()

        # Setup browser size
        options.add_argument("--width=1920")
        options.add_argument("--height=1080")
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

        # Invoke Firefox browser, maximize browser window
        try: 
            service = FirefoxService()
            cls.driver = webdriver.Firefox(service=service, options=options)
            cls.driver.maximize_window()
        except WebDriverException as e:
            raise Exception(f"Browser failed to start: {e}")

        # Create screenshots directory
        cls.scr_dir = 'screenshots'
        try:
            if os.path.exists(cls.scr_dir):
                shutil.rmtree(cls.scr_dir)
            os.makedirs(cls.scr_dir, exist_ok=True)
        except Exception as e:
            raise Exception(f"Failed to create screenshot directory: {e}")

    @classmethod
    def teardown_class(cls):
        """Close browser after all tests."""
        try:
            time.sleep(1)
            cls.driver.quit()
        except Exception:
            pass

    # Load all test cases from CSV and run one test per row
    @pytest.mark.parametrize(
        "test_case_number,expected,discount,qty1,qty2,qty3,qty4,qty5,qty6,qty7,qty8",
        get_test_data()
    )

    def test_menu_calculation(self, test_case_number, expected, discount, qty1, qty2, qty3, qty4, qty5, qty6, qty7, qty8):
        driver = self.driver
        error_message = None

        # Website access point
        try:
            driver.get("http://localhost:8080/DessertShop/#/")
        except Exception as e:
            error_message = f"Failed to access website: {e}"
            pytest.fail(error_message)

        # Toggle discount
        try:
            toggle = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.NAME, "discount"))
            )
            is_checked = toggle.is_selected()

            if discount.upper() == "ON" and not is_checked:
                toggle.click()
            elif discount.upper() == "OFF" and is_checked:
                toggle.click()

        except Exception as e:
            error_message = f"Discount toggle not found or not clickable: {e}"
            self.save_screenshot(test_case_number, "failed")
            pytest.fail(error_message)

        # Fill quantity input fields
        qty_values = [qty1, qty2, qty3, qty4, qty5, qty6, qty7, qty8]

        try:
            # Insert value into each input fields through a loop
            for i, qty in enumerate(qty_values, start=1):
                field = WebDriverWait(driver, 5).until(
                    EC.visibility_of_element_located((By.NAME, f"qty{i}"))
                )
                field.clear()
                field.send_keys(qty)
        except Exception as e:
            error_message = f"Failed to enter quantity input: {e}"
            self.save_screenshot(test_case_number, "failed")
            pytest.fail(error_message)

        # Wait for 2 seconds before proceeding to next page
        time.sleep(2)

        # Submit order
        try:
            submit_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.NAME, "submit_button"))
            )
            submit_btn.click()
        except Exception as e:
            error_message = f"Submit button not found or not clickable: {e}"
            self.save_screenshot(test_case_number, "failed")
            pytest.fail(error_message)

        # Get the actual value from the website
        try:
            total_elem = WebDriverWait(driver, 5).until(
                EC.visibility_of_element_located((By.NAME, "total_amount"))
            )
            actual_value = total_elem.text
        except Exception as e:
            error_message = f"Could not read total_amount field: {e}"
            self.save_screenshot(test_case_number, "failed")
            pytest.fail(error_message)

        # Get test case result (passes/failed)
        if actual_value == expected:
            result_type = "passed"
        else:
            result_type = "failed"
        
        # Print test case output to console
        print(f"Test Case {test_case_number} {result_type.upper()}")
        print(f"Discount: {discount}")
        print(f"Inputs: {[qty1, qty2, qty3, qty4, qty5, qty6, qty7, qty8]}")
        print(f"Expected: {expected}, Actual: {actual_value}")

        # Save screenshot
        self.save_screenshot(test_case_number, result_type)
        
        # Assert to make pytest recognize pass/fail
        assert actual_value == expected, f"Expected {expected}, but got {actual_value}"
    
    # Save a full page screenshot for the given test case
    def save_screenshot(self, test_case_number, result_type):
        filename = f"testcase_{test_case_number}_{result_type}.png"
        filepath = os.path.join(self.scr_dir, filename)
        try:
            self.driver.save_full_page_screenshot(filepath)
        except Exception as e:
            print(f"Screenshot Failed: {e}")

        # Store the screenshot path for hook to pick up
        if not hasattr(self, "_last_screenshot"):
            self._last_screenshot = {}
        self._last_screenshot[result_type] = filepath
