
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def test_browser_opens_helpdesk():

    options = Options()

    options.add_argument("--start-maximized")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-first-run")

    print("\n[E2E-001] Starting Chrome...")

    driver = webdriver.Chrome(options=options)

    try:
        print("[E2E-001] Opening Django Helpdesk...")

        driver.get("http://localhost:8080/")

        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located(
                (By.TAG_NAME, "body")
            )
        )

        print("[E2E-001] Page title:", driver.title)
        print("[E2E-001] Current URL:", driver.current_url)

        assert "helpdesk" in driver.title.lower()

        screenshot_path = Path(
            "screenshots/selenium/E2E-001.png"
        )

        screenshot_path.parent.mkdir(
            parents=True, exist_ok=True
        )

        assert driver.save_screenshot(
            str(screenshot_path)
        )

        print("[E2E-001] Screenshot saved.")
        print("[E2E-001] PASSED")

        time.sleep(5)

    finally:
        driver.quit()
