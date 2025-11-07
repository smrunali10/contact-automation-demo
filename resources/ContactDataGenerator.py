from robot.api.deco import keyword
import uuid, random
from datetime import datetime, timedelta

class ContactDataGenerator:
    @keyword("Generate Multiple Realistic Contacts")
    def generate_multiple_realistic_contacts(self, count=3):
        first_names = ["Aarav", "Isha", "Rohan", "Meera", "Kabir", "Anaya", "Dev", "Tara"]
        last_names = ["Sharma", "Patil", "Verma", "Reddy", "Kapoor", "Joshi", "Mehta", "Singh"]

        addresses = [
            {"street1": "12 MG Road", "street2": "Apt 4B", "city": "Pune", "state": "Maharashtra", "postal": "411001", "country": "India"},
            {"street1": "88 Brigade Road", "street2": "Suite 12", "city": "Bangalore", "state": "Karnataka", "postal": "560001", "country": "India"},
            {"street1": "5 Connaught Place", "street2": "Block D", "city": "Delhi", "state": "Delhi", "postal": "110001", "country": "India"},
            {"street1": "21 Marine Drive", "street2": "Floor 3", "city": "Mumbai", "state": "Maharashtra", "postal": "400020", "country": "India"},
            {"street1": "7 Residency Road", "street2": "Unit 5", "city": "Chennai", "state": "Tamil Nadu", "postal": "600002", "country": "India"}
        ]

        contacts = []
        for _ in range(count):
            first = random.choice(first_names)
            last = random.choice(last_names)
            birthdate = (datetime.today() - timedelta(days=random.randint(7000, 15000))).strftime("%Y-%m-%d")
            phone = str(9000000000 + random.randint(0, 999999))
            email = f"{first.lower()}.{last.lower()}@example.com"
            address = random.choice(addresses)

            contact = {
                "first": first,
                "last": last,
                "birthdate": birthdate,
                "email": email,
                "phone": phone,
                "street1": address["street1"],
                "street2": address["street2"],
                "city": address["city"],
                "state": address["state"],
                "postal": address["postal"],
                "country": address["country"]
            }
            contacts.append(contact)
        return contacts
