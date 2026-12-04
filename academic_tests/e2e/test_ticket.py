
import os
import re
import time
from uuid import uuid4

import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from academic_tests.e2e.test_login import (
    driver,
    login,
    save_screenshot
)


BASE_URL = "http://localhost:8080"
CREATE_TICKET_URL = BASE_URL + "/tickets/submit/"


@pytest.fixture
def logged_in_driver(driver):

    login(
        driver,
        os.environ["E2E_USERNAME"],
        os.environ["E2E_PASSWORD"]
    )

    WebDriverWait(driver, 15).until(
        EC.url_to_be(BASE_URL + "/dashboard/")
    )

    return driver



def submit_ticket_form(driver, test_id):

    locator = (
        By.CSS_SELECTOR,
        "form:has(#id_title) button[type='submit']"
    )

    button = WebDriverWait(driver, 15).until(
        EC.element_to_be_clickable(locator)
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center', behavior: 'instant'});",
        button
    )

    button = WebDriverWait(driver, 15).until(
        EC.element_to_be_clickable(locator)
    )

    print("[DEBUG] Button text:", button.text)

    print("[DEBUG] Button position:", driver.execute_script(
        """
        const r = arguments[0].getBoundingClientRect();
        return {
            x: r.x,
            y: r.y,
            width: r.width,
            height: r.height,
            viewportHeight: window.innerHeight
        };
        """, button
    ))

    save_screenshot(driver, test_id + "-before-click-v2")

    try:
        button.click()

    except Exception:
        save_screenshot(driver, test_id + "-click-error-v2")
        raise


def open_ticket_form(driver):

    driver.get(CREATE_TICKET_URL)

    WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located(
            (By.ID, "id_title")
        )
    )


def select_queue(driver):

    queue = driver.find_element(By.ID, "id_queue")

    if queue.tag_name == "select":

        queue_select = Select(queue)

        valid_options = [
            option for option in queue_select.options
            if option.get_attribute("value")
            and option.is_enabled()
        ]

        assert valid_options, "No available queue"

        queue_select.select_by_value(
            valid_options[0].get_attribute("value")
        )

    else:
        assert queue.get_attribute("value")


# E2E-005: Open ticket creation form
def test_ticket_form_access(logged_in_driver):

    driver = logged_in_driver

    print("\n[E2E-005] Opening ticket form...")

    open_ticket_form(driver)

    assert driver.find_element(
        By.ID, "id_title"
    ).is_displayed()

    assert driver.find_element(
        By.ID, "id_body"
    ).is_displayed()

    assert driver.find_element(
        By.ID, "id_priority"
    ).is_displayed()

    save_screenshot(driver, "E2E-005")

    print("[E2E-005] Ticket form verified.")

    time.sleep(2)


# E2E-006: Create a valid ticket
def test_create_ticket(logged_in_driver):

    driver = logged_in_driver

    open_ticket_form(driver)

    title = "Academic Test " + uuid4().hex[:8]
    description = "Computer network connection problem."

    print("\n[E2E-006] Creating ticket:", title)

    select_queue(driver)

    driver.find_element(
        By.ID, "id_title"
    ).send_keys(title)

    driver.find_element(
        By.ID, "id_body"
    ).send_keys(description)

    Select(
        driver.find_element(By.ID, "id_priority")
    ).select_by_value("2")

    save_screenshot(driver, "E2E-006-before")

    time.sleep(2)

    submit_ticket_form(driver, "E2E-006")

    WebDriverWait(driver, 15).until(
        EC.url_matches(r"/tickets/\d+/?$")
    )

    ticket_url = driver.current_url

    heading = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located(
            (By.TAG_NAME, "h2")
        )
    )

    assert title in heading.text

    assert description in driver.find_element(
        By.TAG_NAME, "body"
    ).text

    # Reload to verify persistence.
    driver.refresh()

    WebDriverWait(driver, 15).until(
        EC.text_to_be_present_in_element(
            (By.TAG_NAME, "h2"), title
        )
    )

    assert driver.current_url == ticket_url

    print("[E2E-006] Ticket created:", ticket_url)

    save_screenshot(driver, "E2E-006-after")

    time.sleep(3)


# E2E-007: Missing required ticket title
def test_missing_ticket_title(logged_in_driver):

    driver = logged_in_driver

    open_ticket_form(driver)
    select_queue(driver)

    print("\n[E2E-007] Testing empty title...")

    driver.find_element(
        By.ID, "id_body"
    ).send_keys("Ticket without a title.")

    title_input = driver.find_element(
        By.ID, "id_title"
    )

    submit_ticket_form(driver, "E2E-007")

    assert driver.execute_script(
        "return arguments[0].validity.valueMissing;",
        title_input
    )

    assert driver.current_url == CREATE_TICKET_URL

    save_screenshot(driver, "E2E-007")

    print("[E2E-007] Missing title blocked.")

    time.sleep(2)


# E2E-008: Missing required description
def test_missing_ticket_description(logged_in_driver):

    driver = logged_in_driver

    open_ticket_form(driver)
    select_queue(driver)

    print("\n[E2E-008] Testing empty description...")

    driver.find_element(
        By.ID, "id_title"
    ).send_keys("Ticket without description")

    body_input = driver.find_element(
        By.ID, "id_body"
    )

    submit_ticket_form(driver, "E2E-008")

    assert driver.execute_script(
        "return arguments[0].validity.valueMissing;",
        body_input
    )

    assert driver.current_url == CREATE_TICKET_URL

    save_screenshot(driver, "E2E-008")

    print("[E2E-008] Missing description blocked.")

    time.sleep(2)


# E2E-009: Maximum title input length
def test_ticket_title_max_length(logged_in_driver):

    driver = logged_in_driver

    open_ticket_form(driver)

    title_input = driver.find_element(
        By.ID, "id_title"
    )

    title_input.send_keys("A" * 201)

    actual_value = title_input.get_property("value")

    assert len(actual_value) == 200

    print("\n[E2E-009] Input length:",
          len(actual_value))

    save_screenshot(driver, "E2E-009")

    time.sleep(2)
