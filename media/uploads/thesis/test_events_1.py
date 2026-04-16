from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import traceback
import time

driver = webdriver.Chrome()
driver.maximize_window()

try:
    wait = WebDriverWait(driver, 10)
    BASE = "http://127.0.0.1:8000"
    passed = 0
    failed = 0

    # ─────────────────────────────────────────────────────────────
    #  HELPERS
    # ─────────────────────────────────────────────────────────────
    def login(username="teacher1", password="StrongPass123"):
        driver.get(f"{BASE}/accounts/login/")
        wait.until(EC.presence_of_element_located((By.NAME, "username"))).send_keys(username)
        pw = driver.find_element(By.NAME, "password")
        pw.send_keys(password)
        pw.send_keys(Keys.RETURN)
        wait.until(EC.url_contains("/accounts/dashboard"))

    def safe_click(element):
        """Scroll to element and click via JS to avoid intercepted clicks."""
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        time.sleep(0.3)
        driver.execute_script("arguments[0].click();", element)

    # =============================================================
    #  TEST 1: Unauthenticated user redirected to login
    # =============================================================
    print("\n--- Test 1: Unauthenticated redirect ---")
    driver.get(f"{BASE}/events/")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    assert "login" in driver.current_url, f"Expected login redirect, got {driver.current_url}"
    print("PASSED")
    passed += 1

    # =============================================================
    #  TEST 2: Event list shows events after login
    # =============================================================
    print("\n--- Test 2: Event list shows events ---")
    login("teacher1", "StrongPass123")
    driver.get(f"{BASE}/events/")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    page_text = driver.find_element(By.TAG_NAME, "body").text
    print("Page text preview:", page_text[:300])
    assert "Events" in page_text, "Events heading not found on page"
    print("PASSED")
    passed += 1

    # =============================================================
    #  TEST 3: Filter events by type
    # =============================================================
    print("\n--- Test 3: Filter by event type ---")
    driver.get(f"{BASE}/events/")
    wait.until(EC.presence_of_element_located((By.NAME, "type")))
    type_select = Select(driver.find_element(By.NAME, "type"))
    type_select.select_by_value("workshop")
    filter_btn = driver.find_element(By.CSS_SELECTOR, "button.btn-outline-primary")
    safe_click(filter_btn)
    wait.until(EC.url_contains("type=workshop"))
    print("Current URL:", driver.current_url)
    assert "type=workshop" in driver.current_url, "Filter not applied in URL"
    print("PASSED")
    passed += 1

    # =============================================================
    #  TEST 4: Filter by organizer category
    # =============================================================
    print("\n--- Test 4: Filter by organizer ---")
    driver.get(f"{BASE}/events/")
    wait.until(EC.presence_of_element_located((By.NAME, "organizer")))
    org_select = Select(driver.find_element(By.NAME, "organizer"))
    org_select.select_by_value("club")
    filter_btn = driver.find_element(By.CSS_SELECTOR, "button.btn-outline-primary")
    safe_click(filter_btn)
    wait.until(EC.url_contains("organizer=club"))
    assert "organizer=club" in driver.current_url, "Organizer filter not applied"
    print("PASSED")
    passed += 1

    # =============================================================
    #  TEST 5: Filter by status
    # =============================================================
    print("\n--- Test 5: Filter by status ---")
    driver.get(f"{BASE}/events/")
    wait.until(EC.presence_of_element_located((By.NAME, "status")))
    status_select = Select(driver.find_element(By.NAME, "status"))
    status_select.select_by_value("upcoming")
    filter_btn = driver.find_element(By.CSS_SELECTOR, "button.btn-outline-primary")
    safe_click(filter_btn)
    wait.until(EC.url_contains("status=upcoming"))
    assert "status=upcoming" in driver.current_url, "Status filter not applied"
    print("PASSED")
    passed += 1

    # =============================================================
    #  TEST 6: Click Details → go to event detail page
    # =============================================================
    print("\n--- Test 6: Navigate to event detail ---")
    driver.get(f"{BASE}/events/")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    time.sleep(1)
    # Use CSS selector to find "Details" links (icon inside <a> breaks LINK_TEXT)
    details_links = driver.find_elements(By.CSS_SELECTOR, "a.btn-outline-primary[href*='/events/']")
    print(f"Found {len(details_links)} detail link(s)")
    if len(details_links) > 0:
        safe_click(details_links[0])
        # Wait until URL has a numeric ID like /events/1/
        wait.until(EC.url_matches(r".*/events/\d+/"))
        time.sleep(1)
        page_text = driver.find_element(By.TAG_NAME, "body").text
        print("Detail page URL:", driver.current_url)
        print("Detail page text preview:", page_text[:500])
        # Check for any content that's on the detail page
        assert "/events/" in driver.current_url, "Not on event detail page"
        assert "About this event" in page_text or "Date" in page_text or "register" in page_text.lower(), "Event detail content not found"
        print("PASSED")
        passed += 1
    else:
        print("SKIPPED — no events found to click (create an event first)")

    # =============================================================
    #  TEST 7: Register for an event (toggle)
    # =============================================================
    print("\n--- Test 7: Register for event ---")
    driver.get(f"{BASE}/events/")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    time.sleep(1)
    details_links = driver.find_elements(By.CSS_SELECTOR, "a.btn-outline-primary[href*='/events/']")
    if len(details_links) > 0:
        safe_click(details_links[0])
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        page_text = driver.find_element(By.TAG_NAME, "body").text

        # Find the register/cancel link by href pattern
        reg_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/register/']")
        if reg_links:
            button_text = reg_links[0].text
            print(f"Button shows: '{button_text}'")
            safe_click(reg_links[0])
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            page_text = driver.find_element(By.TAG_NAME, "body").text

            if "Register" in button_text:
                assert "Cancel Registration" in page_text, "Registration did not toggle"
                print("PASSED — registered successfully")
            else:
                assert "Register from UniLink" in page_text, "Unregistration did not toggle"
                print("PASSED — unregistered successfully")
            passed += 1
        else:
            print("SKIPPED — register link not found")
    else:
        print("SKIPPED — no events available")

    # =============================================================
    #  TEST 8: Toggle registration back (unregister/re-register)
    # =============================================================
    print("\n--- Test 8: Toggle registration back ---")
    reg_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/register/']")
    if reg_links:
        button_text = reg_links[0].text
        print(f"Button shows: '{button_text}'")
        safe_click(reg_links[0])
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        page_text = driver.find_element(By.TAG_NAME, "body").text

        if "Cancel" in button_text:
            assert "Register from UniLink" in page_text, "Unregistration did not toggle"
            print("PASSED — unregistered successfully")
        else:
            assert "Cancel Registration" in page_text, "Registration did not toggle"
            print("PASSED — registered successfully")
        passed += 1
    else:
        print("SKIPPED — register link not found on current page")

    # =============================================================
    #  TEST 9: Teacher sees Create Event button on list page
    # =============================================================
    print("\n--- Test 9: Teacher sees Create Event button ---")
    driver.get(f"{BASE}/events/")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    time.sleep(1)
    # Use CSS selector — the link has href to create and icon inside breaks text match
    create_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/events/create/']")
    print(f"Found {len(create_links)} create link(s)")
    assert len(create_links) > 0, "Create Event button not visible for teacher"
    print("PASSED")
    passed += 1

    # =============================================================
    #  TEST 10: Teacher can open Create Event form
    # =============================================================
    print("\n--- Test 10: Teacher opens create form ---")
    driver.get(f"{BASE}/events/create/")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    page_text = driver.find_element(By.TAG_NAME, "body").text
    assert "Create Event" in page_text or "event" in page_text.lower(), "Create Event form not loaded"
    # Check that form fields exist
    driver.find_element(By.NAME, "title")
    driver.find_element(By.NAME, "description")
    driver.find_element(By.NAME, "venue")
    print("PASSED")
    passed += 1

    # =============================================================
    #  TEST 11: Teacher creates a new event
    # =============================================================
    print("\n--- Test 11: Teacher creates event ---")
    driver.get(f"{BASE}/events/create/")
    wait.until(EC.presence_of_element_located((By.NAME, "title")))

    unique_title = f"Selenium Event {int(time.time())}"
    driver.find_element(By.NAME, "title").send_keys(unique_title)
    driver.find_element(By.NAME, "description").send_keys("This event was created by Selenium test")

    Select(driver.find_element(By.NAME, "organizer_category")).select_by_value("club")
    Select(driver.find_element(By.NAME, "event_type")).select_by_value("seminar")

    # Use JavaScript to set date/time — send_keys depends on OS locale
    date_input = driver.find_element(By.NAME, "date")
    driver.execute_script("arguments[0].value = '2026-06-15';", date_input)

    time_input = driver.find_element(By.NAME, "time")
    driver.execute_script("arguments[0].value = '14:00';", time_input)

    driver.find_element(By.NAME, "venue").send_keys("Room 404")

    submit_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    safe_click(submit_btn)
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

    page_text = driver.find_element(By.TAG_NAME, "body").text
    print("Redirected URL:", driver.current_url)
    assert unique_title in page_text, f"Created event '{unique_title}' not found on page"
    print("PASSED")
    passed += 1

    # =============================================================
    #  TEST 12: Empty form shows validation errors
    # =============================================================
    print("\n--- Test 12: Empty form shows errors ---")
    driver.get(f"{BASE}/events/create/")
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "button[type='submit']")))
    submit_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    safe_click(submit_btn)
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

    errors = driver.find_elements(By.CSS_SELECTOR, ".text-danger")
    assert len(errors) > 0, "No validation errors shown for empty form"
    print(f"PASSED — {len(errors)} validation error(s) shown")
    passed += 1

    # =============================================================
    #  TEST 13: Student cannot create event (redirect)
    # =============================================================
    print("\n--- Test 13: Student cannot create event ---")
    driver.get(f"{BASE}/accounts/logout/")
    time.sleep(1)
    login("student1", "StrongPass123")

    driver.get(f"{BASE}/events/create/")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    print("Student create URL:", driver.current_url)
    assert "create" not in driver.current_url, "Student was NOT redirected from create page"
    print("PASSED")
    passed += 1

    # =============================================================
    #  SUMMARY
    # =============================================================
    print(f"\n{'='*50}")
    print(f"EVENT TESTS COMPLETE: {passed} passed, {failed} failed")
    print(f"{'='*50}")

except Exception as e:
    print("\nEvent test FAILED!")
    print("Error type:", type(e).__name__)
    print("Error:", e)
    traceback.print_exc()
    driver.save_screenshot("event_test_failure.png")
    print("Screenshot saved as event_test_failure.png")

finally:
    driver.quit()
