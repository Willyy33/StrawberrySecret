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
            for row in reader:
                # Convert values to list first, then unpack
                values = list(row.values())
                test_data.append(tuple(values))
    except Exception as e:
        raise Exception(f"Failed to read CSV file: {e}")
    
    return test_data

class TestMenuCalculation:
    @classmethod
    def setup_class(cls):
        """Initialize Firefox browser and setup directories."""
        # Setup Firefox
        options = FirefoxOptions()

        # Use when running locally using Firefox and geckodriver executables
        # options.binary_location = "firefox-win32/firefox.exe"
        # geckodriver_path = "geckodriver-win32/geckodriver.exe"

        # if not os.path.exists(options.binary_location):
        #     raise FileNotFoundError(f"Firefox binary not found: {options.binary_location}")
            
        # if not os.path.exists(geckodriver_path):
        #     raise FileNotFoundError(f"Geckodriver not found: {geckodriver_path}")
        
        # Setup browser size
        options.add_argument("--width=1920")
        options.add_argument("--height=1080")

        ## Use when running in GitHub Actions
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

        # Invoke Firefox browser, maximize browser window
        service = FirefoxService()
        cls.driver = webdriver.Firefox(service=service, options=options)
        cls.driver.maximize_window()

        # Clean old screenshots and recreate the screenshot directory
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
            # Wait for 1 second before closing
            time.sleep(1)
            # Close browser
            cls.driver.quit()
        except Exception:
            pass

    # Load all test cases from CSV and run one test per row
    @pytest.mark.parametrize(
        "test_id,expected,discount,qty1,qty2,qty3,qty4,qty5,qty6,qty7,qty8",
        get_test_data()
    )

    def test_menu_calculation(self, test_id, expected, discount, qty1, qty2, qty3, qty4, qty5, qty6, qty7, qty8):
        driver = self.driver
        error_message = None

        # Website access point
        try:
            driver.get("http://localhost:8080/DessertShop/#/")
        except Exception as e:
            error_message = f"Failed to access website: {e}"
            pytest.fail(error_message)

        # Toggle discount according to CSV data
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
            pytest.fail(error_message)

        # Wait for 2 seconds before proceeding to next page
        time.sleep(2)

        # Submit order to proceed to the billing page
        try:
            submit_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.NAME, "submit_button"))
            )
            submit_btn.click()
        except Exception as e:
            error_message = f"Submit button not found or not clickable: {e}"
            pytest.fail(error_message)

        # Get the actual value from the billing page
        try:
            total_elem = WebDriverWait(driver, 5).until(
                EC.visibility_of_element_located((By.NAME, "total_amount"))
            )
            actual_value = total_elem.text
        except Exception as e:
            error_message = f"Could not read total_amount field: {e}"
            pytest.fail(error_message)

        try:
            # Use pytest assertion
            assert actual_value == expected, f"Value mismatch: Expected '{expected}' but got '{actual_value}'"
            
            # Take passed screenshot with custom function
            self.save_screenshot(test_id, "pass")
            
            print(f"Test Case {test_id} PASSED")
            print(f"Discount: {discount}")
            print("Inputs:")
            print(f"  Chocolate Crepe Cake: {qty1} Cream Puffs: {qty2}")
            print(f"  Hot Chocolate: {qty3}        Japanese Cheesecake: {qty4}")
            print(f"  Macarons: {qty5}             Matcha Latte: {qty6}")
            print(f"  Cloud Sundae: {qty7}         Tiramisu Cup: {qty8}")
            print(f"Expected: {expected}, Actual: {actual_value}")
            print("\n")

            # Small delay for stability
            time.sleep(1)

        except AssertionError as e:
            # Take failed screenshot with custom function
            self.save_screenshot(test_id, "fail")
            
            # Print failure details
            print(f"Test Case {test_id} FAILED")
            print(f"Discount: {discount}")
            print("Inputs:")
            print(f"  Chocolate Crepe Cake: {qty1} Cream Puffs: {qty2}")
            print(f"  Hot Chocolate: {qty3}        Japanese Cheesecake: {qty4}")
            print(f"  Macarons: {qty5}             Matcha Latte: {qty6}")
            print(f"  Cloud Sundae: {qty7}         Tiramisu Cup: {qty8}")
            print(f"Expected: {expected}, Actual: {actual_value}")
            print(f"Reason: {e}\n")

            # Let pytest handle failure
            raise

    # Save a full page screenshot for the given test case
    def save_screenshot(self, test_id, result_type):
        filename = f"testcase_{test_id}_{result_type}.png"
        filepath = os.path.join(self.scr_dir, filename)
        try:
            self.driver.save_full_page_screenshot(filepath)
        except Exception as e:
            print(f"Screenshot Failed: {e}")

        # Store the screenshot path for hook to pick up
        if not hasattr(self, "_last_screenshot"):
            self._last_screenshot = {}
        self._last_screenshot[result_type] = filepath
