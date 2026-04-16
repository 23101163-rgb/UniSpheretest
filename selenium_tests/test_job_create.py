from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import traceback

driver = webdriver.Chrome()

try:
    wait = WebDriverWait(driver, 10)

    driver.get("http://127.0.0.1:8000/accounts/login/")
    driver.maximize_window()

    wait.until(EC.presence_of_element_located((By.NAME, "username"))).send_keys("teacher1")
    password = driver.find_element(By.NAME, "password")
    password.send_keys("StrongPass123")
    password.send_keys(Keys.RETURN)

    wait.until(EC.url_contains("/accounts/dashboard"))

    driver.get("http://127.0.0.1:8000/events/create/")
    wait.until(EC.presence_of_element_located((By.NAME, "title")))

    driver.find_element(By.NAME, "title").send_keys("Selenium Event")
    driver.find_element(By.NAME, "description").send_keys("Created by selenium")
    driver.find_element(By.NAME, "organizer_category").send_keys("Club Event")
    driver.find_element(By.NAME, "event_type").send_keys("Workshop")
    driver.find_element(By.NAME, "date").send_keys("31-12-2026")
    driver.find_element(By.NAME, "time").send_keys("03:00PM")
    driver.find_element(By.NAME, "venue").send_keys("Auditorium")
    driver.find_element(By.NAME, "registration_link").send_keys("https://example.com/event")

    driver.find_element(By.TAG_NAME, "form").submit()

    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    page_text = driver.find_element(By.TAG_NAME, "body").text

    assert "event created successfully" in page_text.lower()
    print("Event create selenium test passed!")

except Exception as e:
    print("Event create selenium test failed!")
    print(type(e).__name__, e)
    traceback.print_exc()
    driver.save_screenshot("event_create_failure.png")

finally:
    driver.quit()