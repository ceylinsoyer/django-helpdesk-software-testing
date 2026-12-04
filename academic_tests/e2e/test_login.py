
import os
import time
from pathlib import Path
from urllib.parse import urlparse

import pytest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException


BASE_URL = "http://localhost:8080"
LOGIN_URL = BASE_URL + "/login/?next=/dashboard/"
DASHBOARD_URL = BASE_URL + "/dashboard/"


@pytest.fixture
def driver():
    options = Options()

    options.add_argument("--start-maximized")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-first-run")

    browser = webdriver.Chrome(options=options)

    yield browser

    browser.quit()


def save_screenshot(driver, test_id):
    path = Path(
        f"screenshots/selenium/{test_id}.png"
    )

    path.parent.mkdir(
        parents=True, exist_ok=True
    )

    assert driver.save_screenshot(str(path))



def login(driver, username, password):

    driver.get(LOGIN_URL)

    wait = WebDriverWait(driver, 15)

    username_input = wait.until(
        EC.visibility_of_element_located(
            (By.ID, "username")
        )
    )

    username_input.send_keys(username)

    password_input = wait.until(
        EC.visibility_of_element_located(
            (By.ID, "password")
        )
    )

    password_input.send_keys(password)

    button_locator = (
        By.CSS_SELECTOR,
        "button[type='submit']"
    )

    try:
        wait.until(
            EC.element_to_be_clickable(button_locator)
        ).click()

    except StaleElementReferenceException:

        print("[DEBUG] Login button reference changed.")
        save_screenshot(driver, "login-stale")

        if urlparse(driver.current_url).path == "/dashboard/":
            return

        if urlparse(driver.current_url).path != "/login/":
            raise

        # Verify that credentials are still present.
        assert driver.find_element(
            By.ID, "username"
        ).get_property("value") == username

        assert (
            driver.find_element(
                By.ID, "password"
            ).get_property("value") == password
        ), "Password field changed before submission"

        # Locate the button again.
        wait.until(
            EC.element_to_be_clickable(button_locator)
        ).click()



# E2E-002: Successful login
def test_successful_login(driver):

    print("\n[E2E-002] Testing successful login...")

    login(
        driver,
        os.environ["E2E_USERNAME"],
        os.environ["E2E_PASSWORD"]
    )

    WebDriverWait(driver, 15).until(
        EC.url_to_be(DASHBOARD_URL)
    )

    assert driver.get_cookie("sessionid") is not None

    driver.get(DASHBOARD_URL)

    assert driver.current_url == DASHBOARD_URL

    save_screenshot(driver, "E2E-002")

    print("[E2E-002] Dashboard access verified.")

    time.sleep(3)


# E2E-003: Incorrect password
def test_invalid_password(driver):

    print("\n[E2E-003] Testing invalid password...")

    login(
        driver,
        os.environ["E2E_USERNAME"],
        "IntentionallyIncorrectPassword"
    )

    error = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, ".alert-danger")
        )
    )

    assert error.is_displayed()

    assert urlparse(
        driver.current_url
    ).path == "/login/"

    save_screenshot(driver, "E2E-003")

    driver.get(DASHBOARD_URL)

    assert urlparse(
        driver.current_url
    ).path == "/login/"

    print("[E2E-003] Unauthorized login blocked.")

    time.sleep(3)


# E2E-004: Empty login form
def test_empty_login_form(driver):

    print("\n[E2E-004] Testing empty login form...")

    driver.get(LOGIN_URL)

    username = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located(
            (By.ID, "username")
        )
    )

    password = driver.find_element(
        By.ID, "password"
    )

    driver.find_element(
        By.CSS_SELECTOR,
        "button[type='submit']"
    ).click()

    assert driver.execute_script(
        "return arguments[0].validity.valueMissing;",
        username
    )

    assert driver.execute_script(
        "return arguments[0].validity.valueMissing;",
        password
    )

    assert urlparse(
        driver.current_url
    ).path == "/login/"

    save_screenshot(driver, "E2E-004")

    print("[E2E-004] Required fields verified.")

    time.sleep(3)
