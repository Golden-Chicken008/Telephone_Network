from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
from sqlalchemy import text
from server.database import SessionLocal
from server.models import Address, Tariff, TariffRule, Client, PhoneNumber, Call, Transaction
from server.config import DataMode, USE_MODE


# ==================== ADDRESS REPOSITORY ====================

class IAddressRepository(ABC):
    @abstractmethod
    def add(self, address: Address) -> Address: ...
    @abstractmethod
    def update(self, address: Address) -> Address: ...
    @abstractmethod
    def delete(self, address_id: int) -> bool: ...
    @abstractmethod
    def get_by_id(self, address_id: int) -> Optional[Address]: ...
    @abstractmethod
    def get_all(self) -> List[Address]: ...
    @abstractmethod
    def find_filtered(self, country: Optional[str] = None, city: Optional[str] = None) -> List[Address]: ...


class ORMAddressRepository(IAddressRepository):
    def __init__(self):
        self.db = SessionLocal()

    def add(self, obj: Address) -> Address:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj: Address) -> Address:
        self.db.merge(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, address_id: int) -> bool:
        obj = self.db.get(Address, address_id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False

    def get_by_id(self, address_id: int) -> Optional[Address]:
        return self.db.get(Address, address_id)

    def get_all(self) -> List[Address]:
        return self.db.query(Address).all()

    def find_filtered(self, country: Optional[str] = None, city: Optional[str] = None) -> List[Address]:
        q = self.db.query(Address)
        if country:
            q = q.filter(Address.country.ilike(f"%{country}%"))
        if city:
            q = q.filter(Address.city.ilike(f"%{city}%"))
        return q.all()


class SQLAddressRepository(IAddressRepository):
    def __init__(self):
        self.session = SessionLocal()
        self.engine = self.session.get_bind()

    def add(self, obj: Address) -> Address:
        with self.engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO address (country, city, street, zip_code)
                VALUES (:country, :city, :street, :zip_code)
            """), {
                "country": obj.country,
                "city": obj.city,
                "street": obj.street,
                "zip_code": obj.zip_code
            })
            new_id = conn.execute(text("SELECT last_insert_rowid()")).scalar()
            conn.commit()
        obj.address_id = new_id
        return obj

    def update(self, obj: Address) -> Address:
        with self.engine.begin() as conn:
            conn.execute(text("""
                UPDATE address 
                SET country=:country, city=:city, street=:street, zip_code=:zip_code 
                WHERE address_id=:address_id
            """), {
                "address_id": obj.address_id,
                "country": obj.country,
                "city": obj.city,
                "street": obj.street,
                "zip_code": obj.zip_code
            })
        return obj

    def delete(self, address_id: int) -> bool:
        with self.engine.begin() as conn:
            res = conn.execute(text("DELETE FROM address WHERE address_id=:id"), {"id": address_id})
        return res.rowcount > 0

    def get_by_id(self, address_id: int) -> Optional[Address]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM address WHERE address_id=:id"), {"id": address_id})
            row = res.fetchone()
        return Address(**row._mapping) if row else None

    def get_all(self) -> List[Address]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM address"))
            return [Address(**r._mapping) for r in res.fetchall()]

    def find_filtered(self, country: Optional[str] = None, city: Optional[str] = None) -> List[Address]:
        sql = "SELECT * FROM address WHERE 1=1"
        params = {}
        if country:
            sql += " AND country LIKE :country"
            params["country"] = f"%{country}%"
        if city:
            sql += " AND city LIKE :city"
            params["city"] = f"%{city}%"
        with self.engine.begin() as conn:
            res = conn.execute(text(sql), params)
            return [Address(**r._mapping) for r in res.fetchall()]


# ==================== TARIFF REPOSITORY ====================

class ITariffRepository(ABC):
    @abstractmethod
    def add(self, tariff: Tariff) -> Tariff: ...
    @abstractmethod
    def update(self, tariff: Tariff) -> Tariff: ...
    @abstractmethod
    def delete(self, tariff_id: int) -> bool: ...
    @abstractmethod
    def get_by_id(self, tariff_id: int) -> Optional[Tariff]: ...
    @abstractmethod
    def get_all(self) -> List[Tariff]: ...
    @abstractmethod
    def find_filtered(self, tariff_name: Optional[str] = None, is_active: Optional[bool] = None) -> List[Tariff]: ...


class ORMTariffRepository(ITariffRepository):
    def __init__(self):
        self.db = SessionLocal()

    def add(self, obj: Tariff) -> Tariff:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj: Tariff) -> Tariff:
        self.db.merge(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, tariff_id: int) -> bool:
        obj = self.db.get(Tariff, tariff_id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False

    def get_by_id(self, tariff_id: int) -> Optional[Tariff]:
        return self.db.get(Tariff, tariff_id)

    def get_all(self) -> List[Tariff]:
        return self.db.query(Tariff).all()

    def find_filtered(self, tariff_name: Optional[str] = None, is_active: Optional[bool] = None) -> List[Tariff]:
        q = self.db.query(Tariff)
        if tariff_name:
            q = q.filter(Tariff.tariff_name.ilike(f"%{tariff_name}%"))
        if is_active is not None:
            q = q.filter(Tariff.is_active == is_active)
        return q.all()


class SQLTariffRepository(ITariffRepository):
    def __init__(self):
        self.session = SessionLocal()
        self.engine = self.session.get_bind()

    def add(self, obj: Tariff) -> Tariff:
        with self.engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO tariffs (tariff_name, description, monthly_fee, included_minutes, is_active)
                VALUES (:tariff_name, :description, :monthly_fee, :included_minutes, :is_active)
            """), {
                "tariff_name": obj.tariff_name,
                "description": obj.description,
                "monthly_fee": obj.monthly_fee,
                "included_minutes": obj.included_minutes,
                "is_active": obj.is_active
            })
            new_id = conn.execute(text("SELECT last_insert_rowid()")).scalar()
            conn.commit()
        obj.tariff_id = new_id
        return obj

    def update(self, obj: Tariff) -> Tariff:
        with self.engine.begin() as conn:
            conn.execute(text("""
                UPDATE tariffs 
                SET tariff_name=:tariff_name, description=:description, 
                    monthly_fee=:monthly_fee, included_minutes=:included_minutes, is_active=:is_active 
                WHERE tariff_id=:tariff_id
            """), {
                "tariff_id": obj.tariff_id,
                "tariff_name": obj.tariff_name,
                "description": obj.description,
                "monthly_fee": obj.monthly_fee,
                "included_minutes": obj.included_minutes,
                "is_active": obj.is_active
            })
        return obj

    def delete(self, tariff_id: int) -> bool:
        with self.engine.begin() as conn:
            res = conn.execute(text("DELETE FROM tariffs WHERE tariff_id=:id"), {"id": tariff_id})
        return res.rowcount > 0

    def get_by_id(self, tariff_id: int) -> Optional[Tariff]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM tariffs WHERE tariff_id=:id"), {"id": tariff_id})
            row = res.fetchone()
        return Tariff(**row._mapping) if row else None

    def get_all(self) -> List[Tariff]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM tariffs"))
            return [Tariff(**r._mapping) for r in res.fetchall()]

    def find_filtered(self, tariff_name: Optional[str] = None, is_active: Optional[bool] = None) -> List[Tariff]:
        sql = "SELECT * FROM tariffs WHERE 1=1"
        params = {}
        if tariff_name:
            sql += " AND tariff_name LIKE :tariff_name"
            params["tariff_name"] = f"%{tariff_name}%"
        if is_active is not None:
            sql += " AND is_active = :is_active"
            params["is_active"] = is_active
        with self.engine.begin() as conn:
            res = conn.execute(text(sql), params)
            return [Tariff(**r._mapping) for r in res.fetchall()]


# ==================== TARIFF RULE REPOSITORY ====================

class ITariffRuleRepository(ABC):
    @abstractmethod
    def add(self, rule: TariffRule) -> TariffRule: ...
    @abstractmethod
    def update(self, rule: TariffRule) -> TariffRule: ...
    @abstractmethod
    def delete(self, tariff_rule_id: int) -> bool: ...
    @abstractmethod
    def get_by_id(self, tariff_rule_id: int) -> Optional[TariffRule]: ...
    @abstractmethod
    def get_all(self) -> List[TariffRule]: ...
    @abstractmethod
    def find_by_tariff(self, tariff_id: int) -> List[TariffRule]: ...


class ORMTariffRuleRepository(ITariffRuleRepository):
    def __init__(self):
        self.db = SessionLocal()

    def add(self, obj: TariffRule) -> TariffRule:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj: TariffRule) -> TariffRule:
        self.db.merge(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, tariff_rule_id: int) -> bool:
        obj = self.db.get(TariffRule, tariff_rule_id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False

    def get_by_id(self, tariff_rule_id: int) -> Optional[TariffRule]:
        return self.db.get(TariffRule, tariff_rule_id)

    def get_all(self) -> List[TariffRule]:
        return self.db.query(TariffRule).all()

    def find_by_tariff(self, tariff_id: int) -> List[TariffRule]:
        return self.db.query(TariffRule).filter(TariffRule.tariff_id == tariff_id).all()


class SQLTariffRuleRepository(ITariffRuleRepository):
    def __init__(self):
        self.session = SessionLocal()
        self.engine = self.session.get_bind()

    def add(self, obj: TariffRule) -> TariffRule:
        with self.engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO tariffs_rule (cost_per_min, currency, tariff_id, rule_type)
                VALUES (:cost_per_min, :currency, :tariff_id, :rule_type)
            """), {
                "cost_per_min": obj.cost_per_min,
                "currency": obj.currency,
                "tariff_id": obj.tariff_id,
                "rule_type": obj.rule_type
            })
            new_id = conn.execute(text("SELECT last_insert_rowid()")).scalar()
            conn.commit()
        obj.tariff_rule_id = new_id
        return obj

    def update(self, obj: TariffRule) -> TariffRule:
        with self.engine.begin() as conn:
            conn.execute(text("""
                UPDATE tariffs_rule 
                SET cost_per_min=:cost_per_min, currency=:currency, 
                    tariff_id=:tariff_id, rule_type=:rule_type 
                WHERE tariff_rule_id=:tariff_rule_id
            """), {
                "tariff_rule_id": obj.tariff_rule_id,
                "cost_per_min": obj.cost_per_min,
                "currency": obj.currency,
                "tariff_id": obj.tariff_id,
                "rule_type": obj.rule_type
            })
        return obj

    def delete(self, tariff_rule_id: int) -> bool:
        with self.engine.begin() as conn:
            res = conn.execute(text("DELETE FROM tariffs_rule WHERE tariff_rule_id=:id"), {"id": tariff_rule_id})
        return res.rowcount > 0

    def get_by_id(self, tariff_rule_id: int) -> Optional[TariffRule]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM tariffs_rule WHERE tariff_rule_id=:id"), {"id": tariff_rule_id})
            row = res.fetchone()
        return TariffRule(**row._mapping) if row else None

    def get_all(self) -> List[TariffRule]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM tariffs_rule"))
            return [TariffRule(**r._mapping) for r in res.fetchall()]

    def find_by_tariff(self, tariff_id: int) -> List[TariffRule]:
        with self.engine.begin() as conn:
            res = conn.execute(
                text("SELECT * FROM tariffs_rule WHERE tariff_id=:tariff_id"), 
                {"tariff_id": tariff_id}
            )
            return [TariffRule(**r._mapping) for r in res.fetchall()]


# ==================== CLIENT REPOSITORY ====================

class IClientRepository(ABC):
    @abstractmethod
    def add(self, client: Client) -> Client: ...
    @abstractmethod
    def update(self, client: Client) -> Client: ...
    @abstractmethod
    def delete(self, client_id: int) -> bool: ...
    @abstractmethod
    def get_by_id(self, client_id: int) -> Optional[Client]: ...
    @abstractmethod
    def get_all(self) -> List[Client]: ...
    @abstractmethod
    def find_filtered(self, full_name: Optional[str] = None, email: Optional[str] = None, is_active: Optional[bool] = None) -> List[Client]: ...


class ORMClientRepository(IClientRepository):
    def __init__(self):
        self.db = SessionLocal()

    def add(self, obj: Client) -> Client:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj: Client) -> Client:
        self.db.merge(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, client_id: int) -> bool:
        obj = self.db.get(Client, client_id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False

    def get_by_id(self, client_id: int) -> Optional[Client]:
        return self.db.get(Client, client_id)

    def get_all(self) -> List[Client]:
        return self.db.query(Client).all()

    def find_filtered(self, full_name: Optional[str] = None, email: Optional[str] = None, is_active: Optional[bool] = None) -> List[Client]:
        q = self.db.query(Client)
        if full_name:
            q = q.filter(Client.full_name.ilike(f"%{full_name}%"))
        if email:
            q = q.filter(Client.email.ilike(f"%{email}%"))
        if is_active is not None:
            q = q.filter(Client.is_active == is_active)
        return q.all()


class SQLClientRepository(IClientRepository):
    def __init__(self):
        self.session = SessionLocal()
        self.engine = self.session.get_bind()

    def add(self, obj: Client) -> Client:
        with self.engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO clients (full_name, email, created_at, is_active, other_contact, address)
                VALUES (:full_name, :email, :created_at, :is_active, :other_contact, :address)
            """), {
                "full_name": obj.full_name,
                "email": obj.email,
                "created_at": obj.created_at or datetime.now(),
                "is_active": obj.is_active,
                "other_contact": obj.other_contact,
                "address": obj.address
            })
            new_id = conn.execute(text("SELECT last_insert_rowid()")).scalar()
            conn.commit()
        obj.client_id = new_id
        return obj

    def update(self, obj: Client) -> Client:
        with self.engine.begin() as conn:
            conn.execute(text("""
                UPDATE clients 
                SET full_name=:full_name, email=:email, is_active=:is_active, 
                    other_contact=:other_contact, address=:address 
                WHERE client_id=:client_id
            """), {
                "client_id": obj.client_id,
                "full_name": obj.full_name,
                "email": obj.email,
                "is_active": obj.is_active,
                "other_contact": obj.other_contact,
                "address": obj.address
            })
        return obj

    def delete(self, client_id: int) -> bool:
        with self.engine.begin() as conn:
            res = conn.execute(text("DELETE FROM clients WHERE client_id=:id"), {"id": client_id})
        return res.rowcount > 0

    def get_by_id(self, client_id: int) -> Optional[Client]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM clients WHERE client_id=:id"), {"id": client_id})
            row = res.fetchone()
        return Client(**row._mapping) if row else None

    def get_all(self) -> List[Client]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM clients"))
            return [Client(**r._mapping) for r in res.fetchall()]

    def find_filtered(self, full_name: Optional[str] = None, email: Optional[str] = None, is_active: Optional[bool] = None) -> List[Client]:
        sql = "SELECT * FROM clients WHERE 1=1"
        params = {}
        if full_name:
            sql += " AND full_name LIKE :full_name"
            params["full_name"] = f"%{full_name}%"
        if email:
            sql += " AND email LIKE :email"
            params["email"] = f"%{email}%"
        if is_active is not None:
            sql += " AND is_active = :is_active"
            params["is_active"] = is_active
        with self.engine.begin() as conn:
            res = conn.execute(text(sql), params)
            return [Client(**r._mapping) for r in res.fetchall()]


# ==================== PHONE NUMBER REPOSITORY ====================

class IPhoneNumberRepository(ABC):
    @abstractmethod
    def add(self, phone_number: PhoneNumber) -> PhoneNumber: ...
    @abstractmethod
    def update(self, phone_number: PhoneNumber) -> PhoneNumber: ...
    @abstractmethod
    def delete(self, number_id: int) -> bool: ...
    @abstractmethod
    def get_by_id(self, number_id: int) -> Optional[PhoneNumber]: ...
    @abstractmethod
    def get_all(self) -> List[PhoneNumber]: ...
    @abstractmethod
    def find_by_client(self, client_id: int) -> List[PhoneNumber]: ...
    @abstractmethod
    def find_by_number(self, phone_number: str) -> Optional[PhoneNumber]: ...


class ORMPhoneNumberRepository(IPhoneNumberRepository):
    def __init__(self):
        self.db = SessionLocal()

    def add(self, obj: PhoneNumber) -> PhoneNumber:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj: PhoneNumber) -> PhoneNumber:
        self.db.merge(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, number_id: int) -> bool:
        obj = self.db.get(PhoneNumber, number_id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False

    def get_by_id(self, number_id: int) -> Optional[PhoneNumber]:
        return self.db.get(PhoneNumber, number_id)

    def get_all(self) -> List[PhoneNumber]:
        return self.db.query(PhoneNumber).all()

    def find_by_client(self, client_id: int) -> List[PhoneNumber]:
        return self.db.query(PhoneNumber).filter(PhoneNumber.client_id == client_id).all()

    def find_by_number(self, phone_number: str) -> Optional[PhoneNumber]:
        return self.db.query(PhoneNumber).filter(PhoneNumber.phone_number == phone_number).first()


class SQLPhoneNumberRepository(IPhoneNumberRepository):
    def __init__(self):
        self.session = SessionLocal()
        self.engine = self.session.get_bind()

    def add(self, obj: PhoneNumber) -> PhoneNumber:
        with self.engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO phone_numbers (client_id, tariff_rule_id, phone_number, status, created_at)
                VALUES (:client_id, :tariff_rule_id, :phone_number, :status, :created_at)
            """), {
                "client_id": obj.client_id,
                "tariff_rule_id": obj.tariff_rule_id,
                "phone_number": obj.phone_number,
                "status": obj.status,
                "created_at": obj.created_at or datetime.now()
            })
            new_id = conn.execute(text("SELECT last_insert_rowid()")).scalar()
            conn.commit()
        obj.number_id = new_id
        return obj

    def update(self, obj: PhoneNumber) -> PhoneNumber:
        with self.engine.begin() as conn:
            conn.execute(text("""
                UPDATE phone_numbers 
                SET client_id=:client_id, tariff_rule_id=:tariff_rule_id, 
                    phone_number=:phone_number, status=:status 
                WHERE number_id=:number_id
            """), {
                "number_id": obj.number_id,
                "client_id": obj.client_id,
                "tariff_rule_id": obj.tariff_rule_id,
                "phone_number": obj.phone_number,
                "status": obj.status
            })
        return obj

    def delete(self, number_id: int) -> bool:
        with self.engine.begin() as conn:
            res = conn.execute(text("DELETE FROM phone_numbers WHERE number_id=:id"), {"id": number_id})
        return res.rowcount > 0

    def get_by_id(self, number_id: int) -> Optional[PhoneNumber]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM phone_numbers WHERE number_id=:id"), {"id": number_id})
            row = res.fetchone()
        return PhoneNumber(**row._mapping) if row else None

    def get_all(self) -> List[PhoneNumber]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM phone_numbers"))
            return [PhoneNumber(**r._mapping) for r in res.fetchall()]

    def find_by_client(self, client_id: int) -> List[PhoneNumber]:
        with self.engine.begin() as conn:
            res = conn.execute(
                text("SELECT * FROM phone_numbers WHERE client_id=:client_id"), 
                {"client_id": client_id}
            )
            return [PhoneNumber(**r._mapping) for r in res.fetchall()]

    def find_by_number(self, phone_number: str) -> Optional[PhoneNumber]:
        with self.engine.begin() as conn:
            res = conn.execute(
                text("SELECT * FROM phone_numbers WHERE phone_number=:phone_number"), 
                {"phone_number": phone_number}
            )
            row = res.fetchone()
        return PhoneNumber(**row._mapping) if row else None


# ==================== CALL REPOSITORY ====================

class ICallRepository(ABC):
    @abstractmethod
    def add(self, call: Call) -> Call: ...
    @abstractmethod
    def update(self, call: Call) -> Call: ...
    @abstractmethod
    def delete(self, call_id: int) -> bool: ...
    @abstractmethod
    def get_by_id(self, call_id: int) -> Optional[Call]: ...
    @abstractmethod
    def get_all(self) -> List[Call]: ...
    @abstractmethod
    def find_by_caller(self, caller_number_id: int) -> List[Call]: ...
    @abstractmethod
    def find_by_callee(self, callee_number_id: int) -> List[Call]: ...
    @abstractmethod
    def find_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Call]: ...


class ORMCallRepository(ICallRepository):
    def __init__(self):
        self.db = SessionLocal()

    def add(self, obj: Call) -> Call:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj: Call) -> Call:
        self.db.merge(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, call_id: int) -> bool:
        obj = self.db.get(Call, call_id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False

    def get_by_id(self, call_id: int) -> Optional[Call]:
        return self.db.get(Call, call_id)

    def get_all(self) -> List[Call]:
        return self.db.query(Call).all()

    def find_by_caller(self, caller_number_id: int) -> List[Call]:
        return self.db.query(Call).filter(Call.caller_number_id == caller_number_id).all()

    def find_by_callee(self, callee_number_id: int) -> List[Call]:
        return self.db.query(Call).filter(Call.callee_number_id == callee_number_id).all()

    def find_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Call]:
        return self.db.query(Call).filter(
            Call.start_time >= start_date,
            Call.end_time <= end_date
        ).all()


class SQLCallRepository(ICallRepository):
    def __init__(self):
        self.session = SessionLocal()
        self.engine = self.session.get_bind()

    def add(self, obj: Call) -> Call:
        with self.engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO calls (caller_number_id, callee_number_id, caller_external_number, 
                                   callee_external_number, start_time, end_time, call_status)
                VALUES (:caller_number_id, :callee_number_id, :caller_external_number, 
                        :callee_external_number, :start_time, :end_time, :call_status)
            """), {
                "caller_number_id": obj.caller_number_id,
                "callee_number_id": obj.callee_number_id,
                "caller_external_number": obj.caller_external_number,
                "callee_external_number": obj.callee_external_number,
                "start_time": obj.start_time,
                "end_time": obj.end_time,
                "call_status": obj.call_status
            })
            new_id = conn.execute(text("SELECT last_insert_rowid()")).scalar()
            conn.commit()
        obj.call_id = new_id
        return obj

    def update(self, obj: Call) -> Call:
        with self.engine.begin() as conn:
            conn.execute(text("""
                UPDATE calls 
                SET caller_number_id=:caller_number_id, callee_number_id=:callee_number_id, 
                    caller_external_number=:caller_external_number, callee_external_number=:callee_external_number, 
                    start_time=:start_time, end_time=:end_time, call_status=:call_status 
                WHERE call_id=:call_id
            """), {
                "call_id": obj.call_id,
                "caller_number_id": obj.caller_number_id,
                "callee_number_id": obj.callee_number_id,
                "caller_external_number": obj.caller_external_number,
                "callee_external_number": obj.callee_external_number,
                "start_time": obj.start_time,
                "end_time": obj.end_time,
                "call_status": obj.call_status
            })
        return obj

    def delete(self, call_id: int) -> bool:
        with self.engine.begin() as conn:
            res = conn.execute(text("DELETE FROM calls WHERE call_id=:id"), {"id": call_id})
        return res.rowcount > 0

    def get_by_id(self, call_id: int) -> Optional[Call]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM calls WHERE call_id=:id"), {"id": call_id})
            row = res.fetchone()
        return Call(**row._mapping) if row else None

    def get_all(self) -> List[Call]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM calls"))
            return [Call(**r._mapping) for r in res.fetchall()]

    def find_by_caller(self, caller_number_id: int) -> List[Call]:
        with self.engine.begin() as conn:
            res = conn.execute(
                text("SELECT * FROM calls WHERE caller_number_id=:caller_number_id"), 
                {"caller_number_id": caller_number_id}
            )
            return [Call(**r._mapping) for r in res.fetchall()]

    def find_by_callee(self, callee_number_id: int) -> List[Call]:
        with self.engine.begin() as conn:
            res = conn.execute(
                text("SELECT * FROM calls WHERE callee_number_id=:callee_number_id"), 
                {"callee_number_id": callee_number_id}
            )
            return [Call(**r._mapping) for r in res.fetchall()]

    def find_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Call]:
        with self.engine.begin() as conn:
            res = conn.execute(
                text("""SELECT * FROM calls 
                        WHERE start_time >= :start_date AND end_time <= :end_date"""), 
                {"start_date": start_date, "end_date": end_date}
            )
            return [Call(**r._mapping) for r in res.fetchall()]


# ==================== TRANSACTION REPOSITORY ====================

class ITransactionRepository(ABC):
    @abstractmethod
    def add(self, transaction: Transaction) -> Transaction: ...
    @abstractmethod
    def update(self, transaction: Transaction) -> Transaction: ...
    @abstractmethod
    def delete(self, transaction_id: int) -> bool: ...
    @abstractmethod
    def get_by_id(self, transaction_id: int) -> Optional[Transaction]: ...
    @abstractmethod
    def get_all(self) -> List[Transaction]: ...
    @abstractmethod
    def find_by_phone_number(self, phone_number_id: int) -> List[Transaction]: ...
    @abstractmethod
    def find_by_call(self, related_call_id: int) -> List[Transaction]: ...
    @abstractmethod
    def find_by_type(self, transaction_type: str) -> List[Transaction]: ...


class ORMTransactionRepository(ITransactionRepository):
    def __init__(self):
        self.db = SessionLocal()

    def add(self, obj: Transaction) -> Transaction:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj: Transaction) -> Transaction:
        self.db.merge(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, transaction_id: int) -> bool:
        obj = self.db.get(Transaction, transaction_id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False

    def get_by_id(self, transaction_id: int) -> Optional[Transaction]:
        return self.db.get(Transaction, transaction_id)

    def get_all(self) -> List[Transaction]:
        return self.db.query(Transaction).all()

    def find_by_phone_number(self, phone_number_id: int) -> List[Transaction]:
        return self.db.query(Transaction).filter(Transaction.phone_number_id == phone_number_id).all()

    def find_by_call(self, related_call_id: int) -> List[Transaction]:
        return self.db.query(Transaction).filter(Transaction.related_call_id == related_call_id).all()

    def find_by_type(self, transaction_type: str) -> List[Transaction]:
        return self.db.query(Transaction).filter(Transaction.transaction_type == transaction_type).all()


class SQLTransactionRepository(ITransactionRepository):
    def __init__(self):
        self.session = SessionLocal()
        self.engine = self.session.get_bind()

    def add(self, obj: Transaction) -> Transaction:
        with self.engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO transactions (phone_number_id, amount, transaction_type, 
                                          description, created_at, related_call_id)
                VALUES (:phone_number_id, :amount, :transaction_type, 
                        :description, :created_at, :related_call_id)
            """), {
                "phone_number_id": obj.phone_number_id,
                "amount": obj.amount,
                "transaction_type": obj.transaction_type,
                "description": obj.description,
                "created_at": obj.created_at or datetime.now(),
                "related_call_id": obj.related_call_id
            })
            new_id = conn.execute(text("SELECT last_insert_rowid()")).scalar()
            conn.commit()
        obj.transaction_id = new_id
        return obj

    def update(self, obj: Transaction) -> Transaction:
        with self.engine.begin() as conn:
            conn.execute(text("""
                UPDATE transactions 
                SET phone_number_id=:phone_number_id, amount=:amount, 
                    transaction_type=:transaction_type, description=:description, 
                    related_call_id=:related_call_id 
                WHERE transaction_id=:transaction_id
            """), {
                "transaction_id": obj.transaction_id,
                "phone_number_id": obj.phone_number_id,
                "amount": obj.amount,
                "transaction_type": obj.transaction_type,
                "description": obj.description,
                "related_call_id": obj.related_call_id
            })
        return obj

    def delete(self, transaction_id: int) -> bool:
        with self.engine.begin() as conn:
            res = conn.execute(text("DELETE FROM transactions WHERE transaction_id=:id"), {"id": transaction_id})
        return res.rowcount > 0

    def get_by_id(self, transaction_id: int) -> Optional[Transaction]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM transactions WHERE transaction_id=:id"), {"id": transaction_id})
            row = res.fetchone()
        return Transaction(**row._mapping) if row else None

    def get_all(self) -> List[Transaction]:
        with self.engine.begin() as conn:
            res = conn.execute(text("SELECT * FROM transactions"))
            return [Transaction(**r._mapping) for r in res.fetchall()]

    def find_by_phone_number(self, phone_number_id: int) -> List[Transaction]:
        with self.engine.begin() as conn:
            res = conn.execute(
                text("SELECT * FROM transactions WHERE phone_number_id=:phone_number_id"), 
                {"phone_number_id": phone_number_id}
            )
            return [Transaction(**r._mapping) for r in res.fetchall()]

    def find_by_call(self, related_call_id: int) -> List[Transaction]:
        with self.engine.begin() as conn:
            res = conn.execute(
                text("SELECT * FROM transactions WHERE related_call_id=:related_call_id"), 
                {"related_call_id": related_call_id}
            )
            return [Transaction(**r._mapping) for r in res.fetchall()]

    def find_by_type(self, transaction_type: str) -> List[Transaction]:
        with self.engine.begin() as conn:
            res = conn.execute(
                text("SELECT * FROM transactions WHERE transaction_type=:transaction_type"), 
                {"transaction_type": transaction_type}
            )
            return [Transaction(**r._mapping) for r in res.fetchall()]


# ==================== FACTORY FUNCTIONS ====================

def get_address_repository() -> IAddressRepository:
    if USE_MODE == DataMode.ORM:
        return ORMAddressRepository()
    return SQLAddressRepository()


def get_tariff_repository() -> ITariffRepository:
    if USE_MODE == DataMode.ORM:
        return ORMTariffRepository()
    return SQLTariffRepository()


def get_tariff_rule_repository() -> ITariffRuleRepository:
    if USE_MODE == DataMode.ORM:
        return ORMTariffRuleRepository()
    return SQLTariffRuleRepository()


def get_client_repository() -> IClientRepository:
    if USE_MODE == DataMode.ORM:
        return ORMClientRepository()
    return SQLClientRepository()


def get_phone_number_repository() -> IPhoneNumberRepository:
    if USE_MODE == DataMode.ORM:
        return ORMPhoneNumberRepository()
    return SQLPhoneNumberRepository()


def get_call_repository() -> ICallRepository:
    if USE_MODE == DataMode.ORM:
        return ORMCallRepository()
    return SQLCallRepository()


def get_transaction_repository() -> ITransactionRepository:
    if USE_MODE == DataMode.ORM:
        return ORMTransactionRepository()
    return SQLTransactionRepository()
