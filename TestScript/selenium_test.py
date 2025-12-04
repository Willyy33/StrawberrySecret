import unittest
import time
import shutil
import csv
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    WebDriverException,
    NoSuchElementException,
    TimeoutException
)

class TestMenuCalculation(unittest.TestCase):
    def setUp(self):
        """Runs before EACH test method - special name"""
        # Use when running locally using Firefox and geckodriver executables        
        options = FirefoxOptions()
        

        # Setup browser size
        options.add_argument("--width=2560")
        options.add_argument("--height=1440")
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

        # Correct Geckodriver path
        gecko_dir = os.environ.get("GECKOWEBDRIVER", r"C:\SeleniumWebDrivers\GeckoDriver")
        gecko_path = os.path.join(gecko_dir, "geckodriver.exe")

        if not os.path.exists(gecko_path):
            raise FileNotFoundError(f"Geckodriver executable not found: {gecko_path}")

        try:
            service = FirefoxService(executable_path=gecko_path)
            self.driver = webdriver.Firefox(service=service, options=options)
            self.driver.maximize_window()
        except WebDriverException as e:
            raise Exception(f"Browser failed to start: {e}")

        # Create screenshots folder if not exist
        os.makedirs("screenshots", exist_ok=True)

        # Prepare results list
        self.results = []

        # Load test cases from CSV
        try:
            CSV_PATH = os.path.join(os.path.dirname(__file__), "test_cases.csv")
            self.test_cases = []
            with open(CSV_PATH, "r") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    self.test_cases.append(row)
        except Exception as e:
            raise Exception(f"Failed to load test_cases.csv: {e}")

    def tearDown(self):
        """Safe browser shutdown after each test"""
        try:
            time.sleep(3)
            self.driver.close()
        except:
            pass

    def scroll_into_view(self, element):
        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'instant', block: 'center'});", element)
        time.sleep(0.3)
    
    def test_menu_calculation(self):
        """Run all test cases from CSV."""
        driver = self.driver

        for i, case in enumerate(self.test_cases, start=1):
            expected_value = case["expected"]
            discount_setting = case["discount"]
            qtys = [case[f"qty{x}"] for x in range(1, 9)]

            try:
                # Load website
                driver.get("http://localhost/DessertShop/#/")

                # Toggle the discount button according to csv 
                toggle = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.NAME, "discount")))
                self.scroll_into_view(toggle)
                is_checked = toggle.is_selected()
                if discount_setting == "ON" and not is_checked: 
                    toggle.click() 
                elif discount_setting == "OFF" and is_checked: 
                    toggle.click()
                time.sleep(0.5)

                # Input quantities
                for index in range(1, 9):
                    name = f"qty{index}"
                    input_field = driver.find_element(By.NAME, name)
                    self.scroll_into_view(input_field)
                    input_field.clear()
                    input_field.send_keys(qtys[index - 1])
                    time.sleep(0.2)

                # Click calculate button
                time.sleep(1)
                button = driver.find_element(By.NAME, 'submit_button')
                self.scroll_into_view(button)
                button.click()
                time.sleep(2)

                # Read total amount result
                actual_value = driver.find_element(By.NAME, 'total_amount').text

                # PASS / FAIL checks
                if actual_value == expected_value:
                    print(f"Test Case {i} PASSED")
                    result_type = "pass"
                else:
                    print(f"Test Case {i} FAILED")
                    result_type = "fail"

                print(f"Discount: {discount_setting}")
                print(f"Inputs: {qtys}")
                print(f"Expected: {expected_value}, Actual: {actual_value}\n")

                # Screenshot
                driver.get_full_page_screenshot_as_file(f"screenshots/testcase_{i}_{result_type}.png")
                self.results.append(f"Test {i}: {result_type.upper()}")

            except (WebDriverException, NoSuchElementException, TimeoutException) as e:
                print(f"Test Case {i} ERROR: {e}\n")
                driver.save_screenshot(f"screenshots/testcase_{i}_error.png")
                self.results.append(f"Test {i}: ERROR ({e})")

if __name__ == "__main__":
    unittest.main()
