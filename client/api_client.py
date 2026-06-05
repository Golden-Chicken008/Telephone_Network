import requests
from datetime import datetime, date
from typing import Optional, List, Dict, Any

BASE_URL = "http://127.0.0.127:8080"


class APIClient:
    def __init__(self):
        self.token = None
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    # ==================== AUTH ====================
    def login(self, username: str, password: str) -> bool:
        resp = self.session.post(
            f"{BASE_URL}/login",
            params={"username": username, "password": password}
        )
        if resp.status_code == 200:
            self.token = resp.json()["access_token"]
            self.session.headers.update({"Authorization": f"Bearer {self.token}"})
            return True
        return False

    def logout(self):
        self.token = None
        self.session.headers.pop("Authorization", None)

    # ==================== ADDRESSES ====================
    def get_addresses(self, country: Optional[str] = None, city: Optional[str] = None) -> List[Dict]:
        params = {}
        if country: params["country"] = country
        if city: params["city"] = city
        resp = self.session.get(f"{BASE_URL}/addresses", params=params)
        return resp.json() if resp.status_code == 200 else []

    def add_address(self, data: dict) -> bool:
        resp = self.session.post(f"{BASE_URL}/addresses", json=data)
        return resp.status_code == 200

    def update_address(self, address_id: int, data: dict) -> bool:
        resp = self.session.put(f"{BASE_URL}/addresses/{address_id}", json=data)
        return resp.status_code == 200

    def delete_address(self, address_id: int) -> bool:
        resp = self.session.delete(f"{BASE_URL}/addresses/{address_id}")
        return resp.status_code == 200

    # ==================== TARIFFS ====================
    def get_tariffs(self, tariff_name: Optional[str] = None, is_active: Optional[bool] = None) -> List[Dict]:
        params = {}
        if tariff_name: params["tariff_name"] = tariff_name
        if is_active is not None: params["is_active"] = is_active
        resp = self.session.get(f"{BASE_URL}/tariffs", params=params)
        return resp.json() if resp.status_code == 200 else []

    def add_tariff(self, data: dict) -> bool:
        resp = self.session.post(f"{BASE_URL}/tariffs", json=data)
        return resp.status_code == 200

    def update_tariff(self, tariff_id: int, data: dict) -> bool:
        resp = self.session.put(f"{BASE_URL}/tariffs/{tariff_id}", json=data)
        return resp.status_code == 200

    def delete_tariff(self, tariff_id: int) -> bool:
        resp = self.session.delete(f"{BASE_URL}/tariffs/{tariff_id}")
        return resp.status_code == 200

    # ==================== TARIFF RULES ====================
    def get_tariff_rules(self) -> List[Dict]:
        resp = self.session.get(f"{BASE_URL}/tariff-rules")
        return resp.json() if resp.status_code == 200 else []

    def get_rules_by_tariff(self, tariff_id: int) -> List[Dict]:
        resp = self.session.get(f"{BASE_URL}/tariffs/{tariff_id}/rules")
        return resp.json() if resp.status_code == 200 else []

    def add_tariff_rule(self, data: dict) -> bool:
        resp = self.session.post(f"{BASE_URL}/tariff-rules", json=data)
        return resp.status_code == 200

    def update_tariff_rule(self, rule_id: int, data: dict) -> bool:
        resp = self.session.put(f"{BASE_URL}/tariff-rules/{rule_id}", json=data)
        return resp.status_code == 200

    def delete_tariff_rule(self, rule_id: int) -> bool:
        resp = self.session.delete(f"{BASE_URL}/tariff-rules/{rule_id}")
        return resp.status_code == 200

    # ==================== CLIENTS ====================
    def get_clients(self, full_name: Optional[str] = None, email: Optional[str] = None,
                    is_active: Optional[bool] = None) -> List[Dict]:
        params = {}
        if full_name: params["full_name"] = full_name
        if email: params["email"] = email
        if is_active is not None: params["is_active"] = is_active
        resp = self.session.get(f"{BASE_URL}/clients", params=params)
        return resp.json() if resp.status_code == 200 else []

    def add_client(self, data: dict) -> bool:
        resp = self.session.post(f"{BASE_URL}/clients", json=data)
        return resp.status_code == 200

    def update_client(self, client_id: int, data: dict) -> bool:
        resp = self.session.put(f"{BASE_URL}/clients/{client_id}", json=data)
        return resp.status_code == 200

    def delete_client(self, client_id: int) -> bool:
        resp = self.session.delete(f"{BASE_URL}/clients/{client_id}")
        return resp.status_code == 200

    # ==================== PHONE NUMBERS ====================
    def get_phone_numbers(self) -> List[Dict]:
        resp = self.session.get(f"{BASE_URL}/phone-numbers")
        return resp.json() if resp.status_code == 200 else []

    def get_phones_by_client(self, client_id: int) -> List[Dict]:
        resp = self.session.get(f"{BASE_URL}/clients/{client_id}/phone-numbers")
        return resp.json() if resp.status_code == 200 else []

    def find_phone_by_number(self, phone_number: str) -> Optional[Dict]:
        resp = self.session.get(f"{BASE_URL}/phone-numbers/lookup/{phone_number}")
        return resp.json() if resp.status_code == 200 else None

    def add_phone_number(self, data: dict) -> bool:
        resp = self.session.post(f"{BASE_URL}/phone-numbers", json=data)
        return resp.status_code == 200

    def update_phone_number(self, number_id: int, data: dict) -> bool:
        resp = self.session.put(f"{BASE_URL}/phone-numbers/{number_id}", json=data)
        return resp.status_code == 200

    def delete_phone_number(self, number_id: int) -> bool:
        resp = self.session.delete(f"{BASE_URL}/phone-numbers/{number_id}")
        return resp.status_code == 200

    # ==================== CALLS ====================
    def get_calls(self) -> List[Dict]:
        resp = self.session.get(f"{BASE_URL}/calls")
        return resp.json() if resp.status_code == 200 else []

    def get_calls_by_caller(self, caller_number_id: int) -> List[Dict]:
        resp = self.session.get(f"{BASE_URL}/calls/caller/{caller_number_id}")
        return resp.json() if resp.status_code == 200 else []

    def get_calls_by_callee(self, callee_number_id: int) -> List[Dict]:
        resp = self.session.get(f"{BASE_URL}/calls/callee/{callee_number_id}")
        return resp.json() if resp.status_code == 200 else []

    def get_calls_by_date_range(self, start_date: str, end_date: str) -> List[Dict]:
        resp = self.session.get(
            f"{BASE_URL}/calls/range",
            params={"start_date": start_date, "end_date": end_date}
        )
        return resp.json() if resp.status_code == 200 else []

    def add_call(self, data: dict) -> bool:
        resp = self.session.post(f"{BASE_URL}/calls", json=data)
        return resp.status_code == 200

    def update_call(self, call_id: int, data: dict) -> bool:
        resp = self.session.put(f"{BASE_URL}/calls/{call_id}", json=data)
        return resp.status_code == 200

    def delete_call(self, call_id: int) -> bool:
        resp = self.session.delete(f"{BASE_URL}/calls/{call_id}")
        return resp.status_code == 200

    # ==================== TRANSACTIONS ====================
    def get_transactions(self) -> List[Dict]:
        resp = self.session.get(f"{BASE_URL}/transactions")
        return resp.json() if resp.status_code == 200 else []

    def get_transactions_by_phone(self, phone_number_id: int) -> List[Dict]:
        resp = self.session.get(f"{BASE_URL}/phone-numbers/{phone_number_id}/transactions")
        return resp.json() if resp.status_code == 200 else []

    def get_transactions_by_call(self, call_id: int) -> List[Dict]:
        resp = self.session.get(f"{BASE_URL}/calls/{call_id}/transactions")
        return resp.json() if resp.status_code == 200 else []

    def get_transactions_by_type(self, transaction_type: str) -> List[Dict]:
        resp = self.session.get(f"{BASE_URL}/transactions/type/{transaction_type}")
        return resp.json() if resp.status_code == 200 else []

    def add_transaction(self, data: dict) -> bool:
        resp = self.session.post(f"{BASE_URL}/transactions", json=data)
        return resp.status_code == 200

    def update_transaction(self, transaction_id: int, data: dict) -> bool:
        resp = self.session.put(f"{BASE_URL}/transactions/{transaction_id}", json=data)
        return resp.status_code == 200

    def delete_transaction(self, transaction_id: int) -> bool:
        resp = self.session.delete(f"{BASE_URL}/transactions/{transaction_id}")
        return resp.status_code == 200
