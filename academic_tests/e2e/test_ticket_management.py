
import time
from uuid import uuid4

import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from academic_tests.e2e.test_login import (
    driver,
    save_screenshot
)

from academic_tests.e2e.test_ticket import (
    logged_in_driver,
    open_ticket_form,
    select_queue,
    submit_ticket_form
)


BASE_URL = "http://localhost:8080"


def click_element(driver, locator):

    element = WebDriverWait(driver, 15).until(
        EC.element_to_be_clickable(locator)
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center', behavior: 'instant'});",
        element
    )

    element.click()


@pytest.fixture
def test_ticket(logged_in_driver):

    driver = logged_in_driver

    open_ticket_form(driver)
    select_queue(driver)

    title = "Management Test " + uuid4().hex[:10]

    driver.find_element(
        By.ID, "id_title"
    ).send_keys(title)

    driver.find_element(
        By.ID, "id_body"
    ).send_keys("Academic ticket management test.")

    Select(
        driver.find_element(By.ID, "id_priority")
    ).select_by_value("2")

    submit_ticket_form(driver, title)

    WebDriverWait(driver, 15).until(
        EC.url_matches(r"/tickets/\d+/?$")
    )

    return {
        "driver": driver,
        "title": title,
        "url": driver.current_url
    }


def open_edit_form(driver, ticket_url):

    driver.get(ticket_url.rstrip("/") + "/edit/")

    WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located(
            (By.ID, "id_title")
        )
    )


def save_ticket_changes(driver):

    click_element(
        driver,
        (
            By.CSS_SELECTOR,
            "form:has(#id_title) input[type='submit']"
        )
    )


# E2E-010: Search ticket by title
def test_search_ticket(test_ticket):

    driver = test_ticket["driver"]
    title = test_ticket["title"]

    driver.get(BASE_URL + "/tickets/")

    click_element(
        driver,
        (By.ID, "advanced-filters")
    )

    click_element(
        driver,
        (By.CSS_SELECTOR,
         "button[data-bs-target='#collapseKeywords']")
    )

    search = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located(
            (By.ID, "id_query")
        )
    )

    search.clear()
    search.send_keys(title)

    click_element(
        driver,
        (By.CSS_SELECTOR,
         "button[form='filtersForm'][type='submit']")
    )

    WebDriverWait(driver, 20).until(
        EC.text_to_be_present_in_element(
            (By.ID, "ticketTable"), title
        )
    )

    ticket_id = test_ticket["url"].rstrip("/").split("/")[-1]

    ticket_link = driver.find_element(
        By.CSS_SELECTOR,
        f"#ticketTable a[href$='/tickets/{ticket_id}/']"
    )

    assert title in ticket_link.text

    save_screenshot(driver, "E2E-010")

    print("\n[E2E-010] Ticket found:", title)

    time.sleep(3)


# E2E-011: Change ticket priority
def test_change_ticket_priority(test_ticket):

    driver = test_ticket["driver"]
    ticket_url = test_ticket["url"]

    open_edit_form(driver, ticket_url)

    priority = Select(
        driver.find_element(By.ID, "id_priority")
    )

    assert priority.first_selected_option.get_attribute(
        "value"
    ) == "2"

    priority.select_by_value("1")

    save_screenshot(driver, "E2E-011-before")

    save_ticket_changes(driver)

    WebDriverWait(driver, 15).until(
        EC.url_to_be(ticket_url)
    )

    # Reopen form to verify saved priority.
    open_edit_form(driver, ticket_url)

    actual_priority = Select(
        driver.find_element(By.ID, "id_priority")
    ).first_selected_option.get_attribute("value")

    assert actual_priority == "1"

    print("\n[E2E-011] Priority changed: 2 -> 1")

    save_screenshot(driver, "E2E-011-after")

    time.sleep(3)


# E2E-012: Edit ticket title
def test_edit_ticket_title(test_ticket):

    driver = test_ticket["driver"]
    ticket_url = test_ticket["url"]
    old_title = test_ticket["title"]

    new_title = "Updated " + old_title

    open_edit_form(driver, ticket_url)

    title_input = driver.find_element(
        By.ID, "id_title"
    )

    assert title_input.get_property("value") == old_title

    title_input.clear()
    title_input.send_keys(new_title)

    save_ticket_changes(driver)

    WebDriverWait(driver, 15).until(
        EC.url_to_be(ticket_url)
    )

    WebDriverWait(driver, 15).until(
        EC.text_to_be_present_in_element(
            (By.TAG_NAME, "h2"), new_title
        )
    )

    driver.refresh()

    WebDriverWait(driver, 15).until(
        EC.text_to_be_present_in_element(
            (By.TAG_NAME, "h2"), new_title
        )
    )

    print("\n[E2E-012] Updated title:", new_title)

    save_screenshot(driver, "E2E-012")

    time.sleep(3)
