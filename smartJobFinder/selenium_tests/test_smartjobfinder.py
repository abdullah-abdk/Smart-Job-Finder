import os
import time
import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By


class SmartJobFinderTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.driver = webdriver.Chrome()
        cls.driver.maximize_window()
        cls.base_url = "http://127.0.0.1:3000/smartJobFinder/frontend"
        os.makedirs("screenshots", exist_ok=True)

    def test_01_homepage_loads(self):
        driver = self.driver
        driver.get(self.base_url + "/index.html")
        time.sleep(2)

        self.assertIn("Smart", driver.page_source)
        driver.save_screenshot("screenshots/01_homepage_loads.png")

    def test_02_successful_login(self):
        driver = self.driver
        driver.get(self.base_url + "/login.html")
        time.sleep(2)

        email_input = driver.find_element(By.CSS_SELECTOR, "input[type='email']")
        password_input = driver.find_element(By.CSS_SELECTOR, "input[type='password']")

        email_input.clear()
        password_input.clear()

        email_input.send_keys("bb@bb.com")
        password_input.send_keys("123456")

        login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        login_button.click()

        time.sleep(2)

        alert = driver.switch_to.alert
        self.assertEqual(alert.text, "Login successful!")
        alert.accept()

        time.sleep(4)

        driver.save_screenshot("screenshots/02_login_successful.png")

        page_text = driver.page_source.lower()

        self.assertTrue(
            "dashboard" in page_text
            or "logout" in page_text
            or "profile" in page_text
            or "welcome" in page_text
            or "jobs" in page_text
        )

    def test_03_invalid_login_validation(self):
        driver = self.driver
        driver.get(self.base_url + "/login.html")
        time.sleep(2)

        email_input = driver.find_element(By.CSS_SELECTOR, "input[type='email']")
        password_input = driver.find_element(By.CSS_SELECTOR, "input[type='password']")

        email_input.clear()
        password_input.clear()

        email_input.send_keys("wronguser@gmail.com")
        password_input.send_keys("wrongpassword")

        login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        login_button.click()

        time.sleep(2)

        try:
            alert = driver.switch_to.alert
            alert_text = alert.text.lower()
            self.assertTrue(
                "invalid" in alert_text
                or "failed" in alert_text
                or "incorrect" in alert_text
                or "error" in alert_text
            )
            alert.accept()
        except:
            page_text = driver.page_source.lower()
            self.assertTrue(
                "invalid" in page_text
                or "failed" in page_text
                or "incorrect" in page_text
                or "error" in page_text
            )

        driver.save_screenshot("screenshots/03_invalid_login_validation.png")

    def test_04_backend_api_response_jobs_loaded(self):
        driver = self.driver
        driver.get(self.base_url + "/jobs.html")
        time.sleep(5)

        page_text = driver.page_source.lower()

        self.assertTrue(
            "job" in page_text
            or "developer" in page_text
            or "company" in page_text
            or "apply" in page_text
        )

        driver.save_screenshot("screenshots/04_backend_api_jobs_loaded.png")

    def test_05_register_page_loads(self):
        driver = self.driver
        driver.get(self.base_url + "/register.html")
        time.sleep(2)

        page_text = driver.page_source.lower()

        self.assertTrue(
            "register" in page_text
            or "signup" in page_text
            or "sign up" in page_text
            or "create account" in page_text
        )

        driver.save_screenshot("screenshots/05_register_page_loads.png")

    def test_06_forgot_password_page_loads(self):
        driver = self.driver
        driver.get(self.base_url + "/forgot-password.html")
        time.sleep(2)

        page_text = driver.page_source.lower()

        self.assertTrue(
            "forgot" in page_text
            or "password" in page_text
            or "reset" in page_text
        )

        driver.save_screenshot("screenshots/06_forgot_password_page_loads.png")

    def test_07_upload_cv_page_loads(self):
        driver = self.driver
        driver.get(self.base_url + "/upload-cv.html")
        time.sleep(2)

        page_text = driver.page_source.lower()

        self.assertTrue(
            "cv" in page_text
            or "resume" in page_text
            or "upload" in page_text
        )

        driver.save_screenshot("screenshots/07_upload_cv_page_loads.png")

    def test_08_cv_upload_form_submission(self):
        driver = self.driver
        driver.get(self.base_url + "/upload-cv.html")
        time.sleep(2)

        # Fill text fields if available
        inputs = driver.find_elements(By.TAG_NAME, "input")

        for inp in inputs:
            input_type = inp.get_attribute("type")

            try:
                if input_type == "text":
                    inp.clear()
                    inp.send_keys("Abdullah Khalid")

                elif input_type == "email":
                    inp.clear()
                    inp.send_keys("bb@bb.com")

                elif input_type == "tel":
                    inp.clear()
                    inp.send_keys("03123456789")

            except:
                pass

        # Upload CV file
        file_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")

        if len(file_inputs) > 0:
            cv_path = os.path.abspath("../backend/uploads/cv/693eeaf79074b23b70b94bf7_CV.pdf")
            file_inputs[0].send_keys(cv_path)

        time.sleep(2)

        # Submit form
        buttons = driver.find_elements(By.TAG_NAME, "button")

        for btn in buttons:
            try:
                if "submit" in btn.get_attribute("type"):
                    btn.click()
                    break
            except:
                pass

        time.sleep(4)

        driver.save_screenshot("screenshots/08_cv_upload_form_submission.png")

        page_text = driver.page_source.lower()

        self.assertTrue(
            "success" in page_text
            or "uploaded" in page_text
            or "submitted" in page_text
            or "cv" in page_text
        )

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()


if __name__ == "__main__":
    unittest.main()