import os
import sys
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Configuration for the college test
BASE_URL = os.getenv("CAFEBOOK_URL", "https://cafebook-two.vercel.app").rstrip("/")
ADMIN_EMAIL = "admin@cafebook.com"
ADMIN_PASSWORD = "CafeBook@123"
WAIT_TIMEOUT = int(os.getenv("CAFEBOOK_WAIT_TIMEOUT", "20"))

# Initialize Chrome WebDriver
driver = webdriver.Chrome()
driver.maximize_window()
wait = WebDriverWait(driver, WAIT_TIMEOUT)


def safe_click(element):
    """Scrolls into view and clicks via JavaScript to avoid overlaps or intercepts."""
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    driver.execute_script("arguments[0].click();", element)


def wait_for_admin_page(heading, loaded_xpath, error_text):
    """Waits for an admin page heading and its loaded content (or an error state)."""
    wait.until(
        EC.visibility_of_element_located((By.XPATH, f"//h1[normalize-space()='{heading}']"))
    )

    result = wait.until(
        lambda d: (
            d.find_elements(By.XPATH, loaded_xpath)
            or d.find_elements(By.XPATH, f"//*[normalize-space()='{error_text}']")
        )
    )

    if result[0].text.strip() == error_text:
        raise Exception(f"'{heading}' page failed to load: {error_text}")


try:
    # -------------------------------------------------------------
    # 1. Open the deployed CafeBook website & navigate to Login
    # -------------------------------------------------------------
    # CafeBook uses a single /login route; administrators are redirected
    # to /admin after a successful sign-in.
    driver.get(BASE_URL)

    sign_in_link = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//a[normalize-space()='Sign in']"))
    )
    safe_click(sign_in_link)

    # -------------------------------------------------------------
    # 2. Log in with the admin account
    # -------------------------------------------------------------
    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//h1[normalize-space()='Sign in to your table.']")
        )
    )

    email_field = wait.until(EC.visibility_of_element_located((By.NAME, "email")))
    email_field.clear()
    email_field.send_keys(ADMIN_EMAIL)

    password_field = driver.find_element(By.NAME, "password")
    password_field.clear()
    password_field.send_keys(ADMIN_PASSWORD)

    submit_btn = driver.find_element(
        By.XPATH, "//button[@type='submit' and contains(., 'Sign in')]"
    )
    safe_click(submit_btn)

    # -------------------------------------------------------------
    # 3. Verify the admin login and dashboard
    # -------------------------------------------------------------
    wait.until(EC.url_contains("/admin"))
    print("Admin Login: PASS", flush=True)

    wait_for_admin_page(
        "Today at a glance",
        "//*[normalize-space()='Total reservations']",
        "The dashboard is having a slow morning",
    )
    print("Admin Dashboard: PASS", flush=True)
    time.sleep(5)

    # -------------------------------------------------------------
    # 4. Navigate to Bookings and verify the page
    # -------------------------------------------------------------
    bookings_link = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//a[@href='/admin/bookings' and normalize-space()='Bookings']")
        )
    )
    safe_click(bookings_link)

    wait.until(EC.url_contains("/admin/bookings"))
    wait_for_admin_page(
        "Bookings",
        "//span[normalize-space()='Customer'] | //*[normalize-space()='No bookings match these filters']",
        "Could not load bookings",
    )
    print("Bookings Page: PASS", flush=True)
    time.sleep(5)

    # -------------------------------------------------------------
    # 5. Navigate to Tables and verify the page
    # -------------------------------------------------------------
    tables_link = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//a[@href='/admin/tables' and normalize-space()='Tables']")
        )
    )
    safe_click(tables_link)

    wait.until(EC.url_contains("/admin/tables"))
    wait_for_admin_page(
        "Tables",
        "//button[normalize-space()='Edit'] | //*[normalize-space()='No tables yet']",
        "Could not load the floor plan",
    )
    print("Tables Page: PASS", flush=True)
    time.sleep(5)

except Exception as err:
    screenshot_file = "admin_failure.png"
    driver.save_screenshot(screenshot_file)
    print(f"\nFailure during test execution: {err}")
    print(f"Saved failure screenshot to '{screenshot_file}'")
    print("\nFINAL RESULT: FAIL")
    sys.exit(1)

finally:
    driver.quit()
