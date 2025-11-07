# import datetime
# import time
# from playwright.sync_api import sync_playwright, expect
# from robot.api.deco import keyword
# from robot.libraries.BuiltIn import BuiltIn
#
# class ContactListUI:
#     def __init__(self):
#         self.playwright = None
#         self.browser = None
#         self.context = None
#         self.page = None
#
#     @keyword("Start Browser Session")
#     def start_browser_session(self):
#         self.playwright = sync_playwright().start()
#         self.browser = self.playwright.chromium.launch(headless=False)
#         self.context = self.browser.new_context()
#         self.page = self.context.new_page()
#
#     @keyword("Open Browser And Login")
#     def open_browser_and_login(self, email, password):
#         self.start_browser_session()
#         self.page.goto("https://thinking-tester-contact-list.herokuapp.com/")
#         time.sleep(1)
#         self.page.get_by_role("textbox", name="Email").fill(email)
#         time.sleep(0.5)
#         self.page.get_by_role("textbox", name="Password").fill(password)
#         time.sleep(0.5)
#         self.page.get_by_role("button", name="Submit").click()
#         expect(self.page.get_by_role("heading")).to_contain_text("Contact List")
#         time.sleep(1)
#
#     @keyword("Add Contact With Data")
#     def add_contact_with_data(self, first, last, birthdate, email, phone, street1, street2, city, state, postal, country):
#         self.page.get_by_role("button", name="Add a New Contact").click()
#         time.sleep(1)
#         contact_data = {
#             "* First Name:": first,
#             "* Last Name:": last,
#             "Date of Birth:": birthdate,
#             "Email:": email,
#             "Phone:": phone,
#             "Street Address 1:": street1,
#             "Street Address 2:": street2,
#             "City": city,
#             "State or Province:": state,
#             "Postal Code": postal,
#             "Country": country
#         }
#
#         for label, value in contact_data.items():
#             self.page.get_by_role("textbox", name=label).fill(value)
#             time.sleep(0.5)
#
#         self.page.get_by_role("button", name="Submit").click()
#         time.sleep(1)
#         self.page.wait_for_selector("#myTable")
#         expect(self.page.locator("#myTable")).to_contain_text(f"{first} {last}")
#         return email
#
#     @keyword("Validate Multiple Contacts In UI")
#     def validate_multiple_contacts_in_ui(self, email_list):
#         self.page.wait_for_selector("#myTable")
#         time.sleep(1)
#         rows = self.page.locator("//table[@id='myTable']//tr[contains(@class,'contactTableBodyRow')]")
#         count = rows.count()
#
#         for target_email in email_list:
#             found = False
#             for i in range(count):
#                 email = rows.nth(i).locator("td:nth-child(4)").inner_text().strip().lower()
#                 if email == target_email.lower():
#                     found = True
#                     break
#             if not found:
#                 raise AssertionError(f"❌ Contact not found in UI: {target_email}")
#
#     @keyword("Validate Contact Address In UI")
#     def validate_contact_address_in_ui(self, target_email, expected_partial_address):
#         self.page.wait_for_selector("#myTable")
#         time.sleep(1)
#         rows = self.page.locator("//table[@id='myTable']//tr[contains(@class,'contactTableBodyRow')]")
#         count = rows.count()
#
#         for i in range(count):
#             email = rows.nth(i).locator("td:nth-child(4)").inner_text().strip().lower()
#             if email == target_email.lower():
#                 street = rows.nth(i).locator("td:nth-child(6)").inner_text()
#                 city_state_postal = rows.nth(i).locator("td:nth-child(7)").inner_text()
#                 full_address = f"{street} {city_state_postal}".strip()
#                 if expected_partial_address not in full_address:
#                     raise AssertionError(f"Expected '{expected_partial_address}' in UI address, but got '{full_address}'")
#                 return
#         raise AssertionError(f"Contact with email {target_email} not found in UI")
#
#     @keyword("Delete Contact By Email")
#     def delete_contact_by_email(self, target_email):
#         self.page.wait_for_selector("table#myTable", timeout=10000)
#         time.sleep(1)
#         contact_row_xpath = f"//tr[contains(@class,'contactTableBodyRow')][td[4][normalize-space(text())='{target_email}']]"
#         contact_row = self.page.locator(contact_row_xpath)
#
#         if contact_row.count() == 0:
#             raise AssertionError(f"Contact with email '{target_email}' not found in UI")
#
#         contact_row.click()
#         time.sleep(1)
#         self.page.wait_for_selector("#delete", timeout=5000)
#         time.sleep(1)
#
#         self.page.once("dialog", lambda dialog: dialog.accept())
#         self.page.locator("#delete").click()
#         time.sleep(2)
#
#     @keyword("Fill Contact Form With Invalid DOB")
#     def fill_contact_form_with_invalid_dob(self):
#         self.page.get_by_role("button", name="Add a New Contact").click()
#         time.sleep(1)
#         contact_data = {
#             "* First Name:": "Test",
#             "* Last Name:": "User",
#             "Date of Birth:": "01-01-1998",  # Invalid format
#             "Email:": "invalid.dob@example.com",
#             "Phone:": "1234567890",
#             "Street Address 1:": "Test Street",
#             "Street Address 2:": "Suite 100",
#             "City": "Testville",
#             "State or Province:": "TestState",
#             "Postal Code": "000000",
#             "Country": "Testland"
#         }
#
#         for label, value in contact_data.items():
#             self.page.get_by_role("textbox", name=label).fill(value)
#             time.sleep(0.5)
#
#         self.page.get_by_role("button", name="Submit").click()
#         time.sleep(1)
#
#     @keyword("Validate DOB Error Message")
#     def validate_dob_error_message(self, expected_message):
#         error_locator = self.page.locator("text=Contact validation failed")
#         expect(error_locator).to_contain_text(expected_message)
#         time.sleep(1)
#
#     @keyword("Validate No Duplicate Contacts In UI")
#     def validate_no_duplicate_contacts_in_ui(self):
#         self.page.wait_for_selector("#myTable")
#         time.sleep(1)
#         rows = self.page.locator("//table[@id='myTable']//tr[contains(@class,'contactTableBodyRow')]")
#         count = rows.count()
#
#         seen_emails = set()
#         for i in range(count):
#             email = rows.nth(i).locator("td:nth-child(4)").inner_text().strip().lower()
#             if email in seen_emails:
#                 raise AssertionError(f"Duplicate contact found in UI: {email}")
#             seen_emails.add(email)
#
#     @keyword("Get Contact Count From UI")
#     def get_contact_count_from_ui(self):
#         self.page.wait_for_selector("#myTable")
#         time.sleep(1)
#         rows = self.page.locator("//tr[contains(@class,'contactTableBodyRow')]")
#         return rows.count()
#
#     @keyword("End Browser Session")
#     def end_browser_session(self):
#         try:
#             status = BuiltIn().get_variable_value("${TEST STATUS}", default="PASS")
#             if status == "FAIL" and self.page:
#                 test_name = BuiltIn().get_variable_value("${TEST NAME}", default="UnknownTest").replace(" ", "_")
#                 timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#                 screenshot_path = f"output/{test_name}_{timestamp}_failure.png"
#                 self.page.screenshot(path=screenshot_path, full_page=True)
#                 BuiltIn().log(f"Screenshot saved: {screenshot_path}", level="INFO")
#         except Exception as e:
#             BuiltIn().log(f"Screenshot capture failed: {str(e)}", level="WARN")
#
#         if self.context:
#             self.context.close()
#         if self.browser:
#             self.browser.close()
#         if self.playwright:
#             self.playwright.stop()
#
#         self.playwright = None
#         self.browser = None
#         self.context = None
#         self.page = None
# #==============================================================================================
#
import datetime
import os

from playwright.sync_api import sync_playwright, expect
from robot.api.deco import keyword
from robot.libraries.BuiltIn import BuiltIn

class ContactListUI:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    @keyword("Start Browser Session")
    def start_browser_session(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False)
        self.context = self.browser.new_context()
        self.page = self.context.new_page()

    @keyword("Open Browser And Login")
    def open_browser_and_login(self, email, password):
        self.start_browser_session()
        BuiltIn().log("Opening login page...", level="INFO")
        self.page.goto("https://thinking-tester-contact-list.herokuapp.com/", timeout=60000)
        self.page.get_by_role("textbox", name="Email").fill(email)
        self.page.get_by_role("textbox", name="Password").fill(password)
        self.page.get_by_role("button", name="Submit").click()
        expect(self.page.get_by_role("heading")).to_contain_text("Contact List")
        self.page.wait_for_selector("#myTable")
        self.page.wait_for_timeout(2000)

    @keyword("Add Contact With Data")
    def add_contact_with_data(self, first, last, birthdate, email, phone, street1, street2, city, state, postal,
                              country):
        BuiltIn().log(f"Adding contact: {first} {last}", level="INFO")
        self.page.get_by_role("button", name="Add a New Contact").click()
        self.page.wait_for_selector("form")

        contact_data = {
            "* First Name:": first,
            "* Last Name:": last,
            "Date of Birth:": birthdate,
            "Email:": email,
            "Phone:": phone,
            "Street Address 1:": street1,
            "Street Address 2:": street2,
            "City": city,
            "State or Province:": state,
            "Postal Code": postal,
            "Country": country
        }

        for label, value in contact_data.items():
            self.page.get_by_role("textbox", name=label).fill(value)
            self.page.wait_for_timeout(500)  # 1 second pause after each field

        self.page.get_by_role("button", name="Submit").click()
        self.page.wait_for_selector("#myTable")
        expect(self.page.locator("#myTable")).to_contain_text(f"{first} {last}")
        self.page.wait_for_timeout(2000)
        return email

    @keyword("Validate Multiple Contacts In UI")
    def validate_multiple_contacts_in_ui(self, email_list):
        self.page.wait_for_selector("#myTable")
        rows = self.page.locator("//table[@id='myTable']//tr[contains(@class,'contactTableBodyRow')]")
        count = rows.count()
        visible_emails = [rows.nth(i).locator("td:nth-child(4)").inner_text().strip().lower() for i in range(count)]
        BuiltIn().log(f"Visible emails: {visible_emails}", level="INFO")
        self.page.wait_for_timeout(2000)


        for target_email in email_list:
            if target_email.lower() not in visible_emails:
                raise AssertionError(f"Contact not found in UI: {target_email}")

    @keyword("Validate Contact Address In UI")
    def validate_contact_address_in_ui(self, target_email, expected_partial_address):
        self.page.wait_for_selector("#myTable")
        rows = self.page.locator("//table[@id='myTable']//tr[contains(@class,'contactTableBodyRow')]")
        count = rows.count()

        for i in range(count):
            email = rows.nth(i).locator("td:nth-child(4)").inner_text().strip().lower()
            if email == target_email.lower():
                street = rows.nth(i).locator("td:nth-child(6)").inner_text()
                city_state_postal = rows.nth(i).locator("td:nth-child(7)").inner_text()
                full_address = f"{street} {city_state_postal}".strip()
                if expected_partial_address not in full_address:
                    raise AssertionError(f"Expected '{expected_partial_address}' in UI address, but got '{full_address}'")
                return
        raise AssertionError(f"Contact with email {target_email} not found in UI")

    @keyword("Delete Contact By Email")
    def delete_contact_by_email(self, target_email):
        self.page.wait_for_selector("#myTable")
        BuiltIn().log(f"Deleting contact: {target_email}", level="INFO")
        contact_row_xpath = f"//tr[contains(@class,'contactTableBodyRow')][td[4][normalize-space(text())='{target_email}']]"
        contact_row = self.page.locator(contact_row_xpath)

        if contact_row.count() == 0:
            raise AssertionError(f"Contact with email '{target_email}' not found in UI")

        contact_row.click()
        self.page.wait_for_timeout(1000)
        self.page.wait_for_selector("#delete")
        self.page.wait_for_timeout(3000)
        self.page.once("dialog", lambda dialog: dialog.accept())
        self.page.locator("#delete").click()
        self.page.wait_for_timeout(5000)

    @keyword("Fill Contact Form With Invalid DOB")
    def fill_contact_form_with_invalid_dob(self):
        self.page.get_by_role("button", name="Add a New Contact").click()
        self.page.wait_for_selector("form")

        contact_data = {
            "* First Name:": "Test",
            "* Last Name:": "User",
            "Date of Birth:": "01-01-1998",  # Invalid format
            "Email:": "invalid.dob@example.com",
            "Phone:": "1234567890",
            "Street Address 1:": "Test Street",
            "Street Address 2:": "Suite 100",
            "City": "Testville",
            "State or Province:": "TestState",
            "Postal Code": "000000",
            "Country": "Testland"
        }

        for label, value in contact_data.items():
            self.page.get_by_role("textbox", name=label).fill(value)

        self.page.get_by_role("button", name="Submit").click()
        self.page.wait_for_timeout(1000)

    @keyword("Validate DOB Error Message")
    def validate_dob_error_message(self, expected_message):
        error_locator = self.page.locator("text=Contact validation failed")
        expect(error_locator).to_contain_text(expected_message)

    @keyword("Validate No Duplicate Contacts In UI")
    def validate_no_duplicate_contacts_in_ui(self):
        self.page.wait_for_selector("#myTable")
        rows = self.page.locator("//table[@id='myTable']//tr[contains(@class,'contactTableBodyRow')]")
        seen_emails = set()

        for i in range(rows.count()):
            email = rows.nth(i).locator("td:nth-child(4)").inner_text().strip().lower()
            if email in seen_emails:
                raise AssertionError(f"Duplicate contact found in UI: {email}")
            seen_emails.add(email)

    @keyword("Get Contact Count From UI")
    def get_contact_count_from_ui(self):
        self.page.wait_for_selector("#myTable")
        rows = self.page.locator("//tr[contains(@class,'contactTableBodyRow')]")
        return rows.count()

    @keyword("End Browser Session")
    def end_browser_session(self):
        try:
            status = BuiltIn().get_variable_value("${TEST STATUS}", default="PASS")
            if status == "FAIL" and self.page:
                test_name = BuiltIn().get_variable_value("${TEST NAME}", default="UnknownTest").replace(" ", "_")
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                screenshot_path = f"output/{test_name}_{timestamp}_failure.png"

                # Take screenshot
                self.page.screenshot(path=screenshot_path, full_page=True)

                # Log absolute path and embed in log.html
                abs_path = os.path.abspath(screenshot_path)
                BuiltIn().log(f"Screenshot saved: {abs_path}", level="INFO")
                BuiltIn().log(f'<img src="{abs_path}" width="800px">', html=True)
        except Exception as e:
            BuiltIn().log(f"Screenshot capture failed: {str(e)}", level="WARN")
        finally:
            if self.context:
                self.context.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()

            self.playwright = None
            self.browser = None
            self.context = None
            self.page = None
