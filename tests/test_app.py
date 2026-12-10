"""Selenium test cases for the notes web application.

Two (plus one bonus) functional tests, executed headless in Chrome:
1. Homepage loads and shows the notes UI.
2. Adding a note through the form stores it and shows it in the list.
3. Deleting a note removes it from the list.

Run:  pytest -v --junitxml=/tests/reports/report.xml
The app URL is taken from APP_URL (default http://app:5000).
"""
import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

APP_URL = os.environ.get("APP_URL", "http://app:5000")


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,800")
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(5)
    yield driver
    driver.quit()


def add_note(driver, title, content=""):
    driver.find_element(By.ID, "note-title").send_keys(title)
    driver.find_element(By.ID, "note-content").send_keys(content)
    driver.find_element(By.ID, "add-note-btn").click()


def test_homepage_loads(driver):
    """Test case 1: the deployed app is reachable and renders the notes UI."""
    driver.get(APP_URL)
    assert "My Notes" in driver.title or "My Notes" in driver.page_source
    assert driver.find_element(By.ID, "notes-list").is_displayed()
    assert driver.find_element(By.ID, "add-note-btn").is_displayed()


def test_add_note(driver):
    """Test case 2: a note added through the form appears in the list."""
    title = "Selenium note " + uuid.uuid4().hex[:8]
    driver.get(APP_URL)
    add_note(driver, title, "created by the Selenium test")
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element((By.ID, "notes-list"), title)
    )
    assert title in driver.find_element(By.ID, "notes-list").text


def test_delete_note(driver):
    """Test case 3: a note added then deleted disappears from the list."""
    title = "Delete me " + uuid.uuid4().hex[:8]
    driver.get(APP_URL)
    add_note(driver, title, "temporary note")
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element((By.ID, "notes-list"), title)
    )
    item = driver.find_element(
        By.XPATH, f"//div[@class='note-item'][.//h3[text()='{title}']]"
    )
    item.find_element(By.CLASS_NAME, "delete-note-btn").click()
    WebDriverWait(driver, 10).until_not(
        EC.text_to_be_present_in_element((By.ID, "notes-list"), title)
    )
    assert title not in driver.find_element(By.ID, "notes-list").text
