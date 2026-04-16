from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import traceback
import time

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

    driver.get("http://127.0.0.1:8000/jobs/create/")
    wait.until(EC.presence_of_element_located((By.NAME, "title")))

    driver.find_element(By.NAME, "title").send_keys("Selenium Job Post")
    driver.find_element(By.NAME, "company_name").send_keys("Selenium Company")

    Select(driver.find_element(By.NAME, "job_type")).select_by_value("job")

    driver.find_element(By.NAME, "description").send_keys("Created by selenium")
    driver.find_element(By.NAME, "required_skills").send_keys("Python, Django")
    driver.find_element(By.NAME, "eligibility").send_keys("CSE students")
    driver.find_element(By.NAME, "salary_range").send_keys("30000-40000")
    driver.find_element(By.NAME, "application_deadline").send_keys("2026-12-31")
    driver.find_element(By.NAME, "application_link").send_keys("https://example.com/apply")

    driver.find_element(By.TAG_NAME, "form").submit()
    time.sleep(2)

    page_text = driver.find_element(By.TAG_NAME, "body").text
    print("Current URL:", driver.current_url)
    print("Page text:\n", page_text)

    assert "job posted successfully" in page_text.lower()
    print("Job create selenium test passed!")

except Exception as e:
    print("Job create selenium test failed!")
    print(type(e).__name__, e)
    traceback.print_exc()
    driver.save_screenshot("job_create_failure.png")
    print("Screenshot saved as job_create_failure.png")

finally:
    driver.quit()