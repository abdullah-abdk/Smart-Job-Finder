import argparse
import os
import time
from datetime import datetime
from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


# Screenshot counter and directory
screenshot_counter = 0
screenshot_dir = None


def init_screenshots():
    global screenshot_dir
    screenshot_dir = Path(__file__).parent / 'test_screenshots'
    screenshot_dir.mkdir(exist_ok=True)
    print(f'Screenshots will be saved to: {screenshot_dir}')


def take_screenshot(driver, step_name):
    global screenshot_counter
    screenshot_counter += 1
    timestamp = datetime.now().strftime('%H%M%S')
    filename = f'{screenshot_counter:02d}_{step_name}_{timestamp}.png'
    filepath = screenshot_dir / filename
    driver.save_screenshot(str(filepath))
    print(f'Screenshot saved: {filename}')
    return filepath



def wait_for(driver, locator, timeout=10):
    return WebDriverWait(driver, timeout).until(EC.visibility_of_element_located(locator))


def click_text(driver, tag, text, timeout=10):
    xpath = f"//{tag}[contains(normalize-space(.), '{text}')][not(contains(@class, 'hidden'))]"
    el = wait_for(driver, (By.XPATH, xpath), timeout)
    el.click()
    return el


def get_toast(driver, timeout=5):
    toast = wait_for(driver, (By.ID, 'toast'), timeout)
    return toast.text.strip(), toast.get_attribute('class')


def set_input_value(driver, field_id, value):
    el = driver.find_element(By.ID, field_id)
    el.clear()
    el.send_keys(value)


def select_dropdown(driver, field_id, value):
    el = driver.find_element(By.ID, field_id)
    for option in el.find_elements(By.TAG_NAME, 'option'):
        if option.text.strip() == value:
            option.click()
            return
    raise ValueError(f"Option '{value}' not found for {field_id}")


def navigate_to_page(driver, page_name):
    return click_text(driver, 'a', page_name)


def open_app(driver, url):
    driver.get(url)
    wait_for(driver, (By.ID, 'loginBtn'))


def invalid_login(driver, email, password):
    set_input_value(driver, 'loginEmail', email)
    set_input_value(driver, 'loginPassword', password)
    click_text(driver, 'button', 'Sign In')
    error = wait_for(driver, (By.ID, 'loginError'))
    return error.text.strip()


def valid_login(driver, email, password):
    set_input_value(driver, 'loginEmail', email)
    set_input_value(driver, 'loginPassword', password)
    click_text(driver, 'button', 'Sign In')
    wait_for(driver, (By.ID, 'appShell'), timeout=15)
    return driver.find_element(By.ID, 'userNameSide').text.strip()


def add_doctor(driver, doctor):
    navigate_to_page(driver, 'Doctors')
    click_text(driver, 'button', '+ Add Doctor')
    wait_for(driver, (By.ID, 'doctorModal'))
    set_input_value(driver, 'dName', doctor['name'])
    set_input_value(driver, 'dSpec', doctor['specialization'])
    set_input_value(driver, 'dDept', doctor['department'])
    set_input_value(driver, 'dPhone', doctor['phone'])
    set_input_value(driver, 'dEmail', doctor.get('email', ''))
    set_input_value(driver, 'dExp', str(doctor.get('experience', 5)))
    select_dropdown(driver, 'dStatus', doctor.get('status', 'Available'))
    click_text(driver, 'button', 'Save Doctor')
    msg, cls = get_toast(driver)
    return msg, cls


def add_patient(driver, patient):
    navigate_to_page(driver, 'Patients')
    click_text(driver, 'button', '+ Add Patient')
    wait_for(driver, (By.ID, 'patientModal'))
    set_input_value(driver, 'pName', patient['name'])
    set_input_value(driver, 'pAge', str(patient['age']))
    select_dropdown(driver, 'pGender', patient.get('gender', 'Male'))
    select_dropdown(driver, 'pBlood', patient.get('bloodGroup', 'A+'))
    set_input_value(driver, 'pPhone', patient['phone'])
    set_input_value(driver, 'pEmail', patient.get('email', ''))
    set_input_value(driver, 'pAddress', patient.get('address', ''))
    select_dropdown(driver, 'pStatus', patient.get('status', 'Outpatient'))
    set_input_value(driver, 'pDiagnosis', patient.get('diagnosis', 'Test case'))
    click_text(driver, 'button', 'Save Patient')
    msg, cls = get_toast(driver)
    return msg, cls


def invalid_doctor_form(driver):
    navigate_to_page(driver, 'Doctors')
    click_text(driver, 'button', '+ Add Doctor')
    wait_for(driver, (By.ID, 'doctorModal'))
    set_input_value(driver, 'dName', '')
    set_input_value(driver, 'dSpec', 'Cardiology')
    set_input_value(driver, 'dDept', 'General')
    set_input_value(driver, 'dPhone', '')
    click_text(driver, 'button', 'Save Doctor')
    msg, cls = get_toast(driver)
    return msg, cls


def invalid_patient_form(driver):
    navigate_to_page(driver, 'Patients')
    click_text(driver, 'button', '+ Add Patient')
    wait_for(driver, (By.ID, 'patientModal'))
    set_input_value(driver, 'pName', '')
    set_input_value(driver, 'pAge', '')
    select_dropdown(driver, 'pGender', 'Female')
    select_dropdown(driver, 'pBlood', 'O+')
    set_input_value(driver, 'pPhone', '')
    click_text(driver, 'button', 'Save Patient')
    msg, cls = get_toast(driver)
    return msg, cls


def main():
    parser = argparse.ArgumentParser(description='Selenium frontend automation for MediCore HMS')
    parser.add_argument('--headless', action='store_true', help='Run Chrome in headless mode')
    args = parser.parse_args()

    # Build file:// URL to local index.html
    index_path = Path(__file__).parent / 'index.html'
    file_url = index_path.as_uri()
    
    # Initialize screenshots directory
    init_screenshots()
    
    options = webdriver.ChromeOptions()
    if args.headless:
        options.add_argument('--headless=new')
        options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1280,900')
    options.add_argument('--ignore-certificate-errors')

    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(10)

    try:
        print(f'Opening frontend from {file_url}')
        open_app(driver, file_url)
        take_screenshot(driver, 'login_screen')

        print('Testing invalid login...')
        invalid_error = invalid_login(driver, 'bad@example.com', 'wrongpass')
        take_screenshot(driver, 'invalid_login_error')
        print('Invalid login error:', invalid_error)

        print('Testing valid login...')
        user_name = valid_login(driver, 'admin@hospital.com', 'admin123')
        take_screenshot(driver, 'valid_login_dashboard')
        print('Logged in user:', user_name)

        print('Testing invalid doctor form...')
        doctor_err_msg, doctor_err_cls = invalid_doctor_form(driver)
        take_screenshot(driver, 'invalid_doctor_form_error')
        print('Invalid doctor toast:', doctor_err_msg, doctor_err_cls)

        print('Testing valid doctor creation...')
        doctor_msg, doctor_cls = add_doctor(driver, {
            'name': 'Dr Test User',
            'specialization': 'Cardiology',
            'department': 'Cardiology',
            'phone': '0300-1234567',
            'email': 'dr.test@example.com',
            'experience': 8,
            'status': 'Available',
        })
        take_screenshot(driver, 'doctor_added_success')
        print('Doctor creation toast:', doctor_msg, doctor_cls)

        print('Testing invalid patient form...')
        patient_err_msg, patient_err_cls = invalid_patient_form(driver)
        take_screenshot(driver, 'invalid_patient_form_error')
        print('Invalid patient toast:', patient_err_msg, patient_err_cls)

        print('Testing valid patient creation...')
        patient_msg, patient_cls = add_patient(driver, {
            'name': 'Test Patient',
            'age': 35,
            'gender': 'Female',
            'bloodGroup': 'O+',
            'phone': '0321-7654321',
            'email': 'patient.test@example.com',
            'address': '123 Test Street',
            'status': 'Outpatient',
            'diagnosis': 'Routine checkup',
        })
        take_screenshot(driver, 'patient_added_success')
        print('Patient creation toast:', patient_msg, patient_cls)

        take_screenshot(driver, 'test_completed')
        print('Selenium frontend smoke test completed successfully.')
        print(f'All screenshots saved to: {screenshot_dir}')
    except (NoSuchElementException, TimeoutException) as exc:
        take_screenshot(driver, 'test_failed_error')
        print('Test failed:', exc)
        raise
    finally:
        time.sleep(2)
        driver.quit()


if __name__ == '__main__':
    main()