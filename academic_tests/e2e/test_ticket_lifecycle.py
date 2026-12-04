
import time
from uuid import uuid4

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from academic_tests.e2e.test_login import (
    driver,
    save_screenshot
)

from academic_tests.e2e.test_ticket import (
    logged_in_driver
)

from academic_tests.e2e.test_ticket_management import (
    test_ticket,
    click_element
)


OPEN = "1"
REOPENED = "2"
RESOLVED = "3"
CLOSED = "4"

RESPOND_FORM = "#ticket-respond-form"

STATUS_LOCATOR = (
    By.CSS_SELECTOR,
    RESPOND_FORM + " input[name='new_status']:checked"
)

OWNER_SELECTOR = (
    "form:not(#ticket-respond-form):has(select[name='owner'])"
)


def open_respond_form(driver):

    tabs = driver.find_elements(By.ID, "respond-tab")

    if tabs and tabs[0].get_attribute("aria-selected") != "true":
        click_element(driver, (By.ID, "respond-tab"))

    WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located(
            (By.ID, "commentBox")
        )
    )


def get_current_status(driver):

    open_respond_form(driver)

    selected = WebDriverWait(driver, 15).until(
        EC.presence_of_element_located(STATUS_LOCATOR)
    )

    return selected.get_property("value")


def submit_response(driver, ticket_url):

    click_element(
        driver,
        (
            By.CSS_SELECTOR,
            RESPOND_FORM + " button[type='submit']"
        )
    )

    WebDriverWait(driver, 15).until(
        EC.url_to_be(ticket_url)
    )


def change_status(driver, ticket_url, status, comment):

    open_respond_form(driver)

    comment_box = driver.find_element(
        By.ID, "commentBox"
    )

    comment_box.clear()
    comment_box.send_keys(comment)

    click_element(
        driver,
        (
            By.CSS_SELECTOR,
            RESPOND_FORM
            + f" input[name='new_status'][value='{status}']"
        )
    )

    submit_response(driver, ticket_url)

    # Reload and verify persistence.
    driver.refresh()

    actual_status = get_current_status(driver)

    assert actual_status == status, (
        f"Expected status {status}, got {actual_status}"
    )

    print("[DEBUG] Saved status:", actual_status)


# E2E-013: Add a comment
def test_add_comment(test_ticket):

    driver = test_ticket["driver"]
    ticket_url = test_ticket["url"]

    comment = "Academic comment " + uuid4().hex[:8]

    assert get_current_status(driver) == OPEN

    driver.find_element(
        By.ID, "commentBox"
    ).send_keys(comment)

    save_screenshot(driver, "E2E-013-before")

    submit_response(driver, ticket_url)

    driver.refresh()

    WebDriverWait(driver, 15).until(
        EC.text_to_be_present_in_element(
            (By.ID, "followup-list"), comment
        )
    )

    # Commenting must not change the ticket status.
    assert get_current_status(driver) == OPEN

    if driver.find_elements(By.ID, "followup-tab"):
        click_element(driver, (By.ID, "followup-tab"))

    save_screenshot(driver, "E2E-013-after")

    print("[E2E-013] Comment saved:", comment)

    time.sleep(2)


# E2E-014: Assign ticket to staff
def test_assign_ticket_to_staff(test_ticket):

    driver = test_ticket["driver"]
    ticket_url = test_ticket["url"]

    owner_locator = (
        By.CSS_SELECTOR,
        OWNER_SELECTOR + " select[name='owner']"
    )

    owner = Select(
        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located(owner_locator)
        )
    )

    old_owner = owner.first_selected_option.get_property("value")

    available = [
        option for option in owner.options
        if option.get_property("value") not in ("", "0", old_owner)
        and option.is_enabled()
    ]

    assert available, "No alternative assignable staff user"

    target = available[0].get_property("value")
    staff_name = available[0].text

    owner.select_by_value(target)

    click_element(
        driver,
        (
            By.CSS_SELECTOR,
            OWNER_SELECTOR + " button[type='submit']"
        )
    )

    WebDriverWait(driver, 15).until(
        EC.url_to_be(ticket_url)
    )

    driver.refresh()

    actual_owner = Select(
        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located(owner_locator)
        )
    ).first_selected_option.get_property("value")

    assert actual_owner == target

    save_screenshot(driver, "E2E-014")

    print("[E2E-014] Assigned to:", staff_name)

    time.sleep(2)


# E2E-015: Open -> Resolved
def test_resolve_ticket(test_ticket):

    driver = test_ticket["driver"]
    ticket_url = test_ticket["url"]

    assert get_current_status(driver) == OPEN

    change_status(
        driver,
        ticket_url,
        RESOLVED,
        "Network problem successfully resolved."
    )

    save_screenshot(driver, "E2E-015")

    print("[E2E-015] Open -> Resolved verified.")

    time.sleep(2)


# E2E-016: Resolved -> Closed
def test_close_ticket(test_ticket):

    driver = test_ticket["driver"]
    ticket_url = test_ticket["url"]

    assert get_current_status(driver) == OPEN

    change_status(
        driver, ticket_url, RESOLVED,
        "Problem resolved."
    )

    assert get_current_status(driver) == RESOLVED

    change_status(
        driver, ticket_url, CLOSED,
        "Resolution confirmed."
    )

    save_screenshot(driver, "E2E-016")

    print("[E2E-016] Resolved -> Closed verified.")

    time.sleep(2)


# E2E-017: Closed -> Reopened
def test_reopen_ticket(test_ticket):

    driver = test_ticket["driver"]
    ticket_url = test_ticket["url"]

    assert get_current_status(driver) == OPEN

    change_status(
        driver, ticket_url, RESOLVED,
        "Initial problem resolved."
    )

    change_status(
        driver, ticket_url, CLOSED,
        "Ticket closed."
    )

    assert get_current_status(driver) == CLOSED

    change_status(
        driver, ticket_url, REOPENED,
        "The problem occurred again."
    )

    save_screenshot(driver, "E2E-017")

    print("[E2E-017] Closed -> Reopened verified.")

    time.sleep(2)


# E2E-018: Invalid status transition
def test_closed_ticket_status_options(test_ticket):

    driver = test_ticket["driver"]
    ticket_url = test_ticket["url"]

    change_status(
        driver, ticket_url, RESOLVED,
        "Problem resolved."
    )

    change_status(
        driver, ticket_url, CLOSED,
        "Ticket closed."
    )

    assert get_current_status(driver) == CLOSED

    options = driver.find_elements(
        By.CSS_SELECTOR,
        RESPOND_FORM + " input[name='new_status']"
    )

    allowed_values = {
        option.get_property("value")
        for option in options
        if option.is_enabled() and option.is_displayed()
    }

    assert REOPENED in allowed_values
    assert CLOSED in allowed_values

    assert RESOLVED not in allowed_values
    assert OPEN not in allowed_values

    print("[E2E-018] Allowed statuses:", allowed_values)

    save_screenshot(driver, "E2E-018")

    time.sleep(2)
