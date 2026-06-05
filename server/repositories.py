from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import text

from server.database import SessionLocal
from server.models import Address, Tariff, TariffRule, Client, PhoneNumber, Call, Transaction
from server.config import DataMode, USE_MODE

T = TypeVar('T')

# ==================== GENERIC REPOSITORY INTERFACE ====================

class IRepository(ABC, Generic[T]):
    @abstractmethod
    def get_by_id(self, id: int) -> Optional[T]:
        pass

    @abstractmethod
    def get_all(self) -> List[T]:
        pass

    @abstractmethod
    def add(self, entity: T) -> T:
        pass

    @abstractmethod
    def update(self, entity: T) -> T:
        pass

    @abstractmethod
    def delete(self, id: int) -> bool:
        pass


# ==================== ORM REPOSITORIES ====================

class AddressRepository(IRepository[Address]):
    def __init__(self, session: Session):
        self.session = session
        self.model = Address

    def get_by_id(self, id: int) -> Optional[Address]:
        return self.session.query(Address).filter(Address.address_id == id).first()

    def get_all(self) -> List[Address]:
        return self.session.query(Address).all()

    def add(self, entity: Address) -> Address:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: Address) -> Address:
        db_entity = self.get_by_id(entity.address_id)
        if db_entity:
            for field, value in entity.__dict__.items():
                if not field.startswith('_') and value is not None:
                    setattr(db_entity, field, value)
            self.session.commit()
            self.session.refresh(db_entity)
        return db_entity

    def delete(self, id: int) -> bool:
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.commit()
            return True
        return False

    def find_filtered(self, country: Optional[str] = None, city: Optional[str] = None) -> List[Address]:
        query = self.session.query(Address)
        if country:
            query = query.filter(Address.country.ilike(f"%{country}%"))
        if city:
            query = query.filter(Address.city.ilike(f"%{city}%"))
        return query.all()


class TariffRepository(IRepository[Tariff]):
    def __init__(self, session: Session):
        self.session = session
        self.model = Tariff

    def get_by_id(self, id: int) -> Optional[Tariff]:
        return self.session.query(Tariff).filter(Tariff.tariff_id == id).first()

    def get_all(self) -> List[Tariff]:
        return self.session.query(Tariff).all()

    def add(self, entity: Tariff) -> Tariff:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: Tariff) -> Tariff:
        db_entity = self.get_by_id(entity.tariff_id)
        if db_entity:
            for field, value in entity.__dict__.items():
                if not field.startswith('_') and value is not None:
                    setattr(db_entity, field, value)
            self.session.commit()
            self.session.refresh(db_entity)
        return db_entity

    def delete(self, id: int) -> bool:
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.commit()
            return True
        return False

    def find_filtered(self, tariff_name: Optional[str] = None, is_active: Optional[bool] = None) -> List[Tariff]:
        query = self.session.query(Tariff)
        if tariff_name:
            query = query.filter(Tariff.tariff_name.ilike(f"%{tariff_name}%"))
        if is_active is not None:
            query = query.filter(Tariff.is_active == is_active)
        return query.all()


class TariffRuleRepository(IRepository[TariffRule]):
    def __init__(self, session: Session):
        self.session = session
        self.model = TariffRule

    def get_by_id(self, id: int) -> Optional[TariffRule]:
        return self.session.query(TariffRule).filter(TariffRule.tariff_rule_id == id).first()

    def get_all(self) -> List[TariffRule]:
        return self.session.query(TariffRule).all()

    def add(self, entity: TariffRule) -> TariffRule:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: TariffRule) -> TariffRule:
        db_entity = self.get_by_id(entity.tariff_rule_id)
        if db_entity:
            for field, value in entity.__dict__.items():
                if not field.startswith('_') and value is not None:
                    setattr(db_entity, field, value)
            self.session.commit()
            self.session.refresh(db_entity)
        return db_entity

    def delete(self, id: int) -> bool:
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.commit()
            return True
        return False

    def find_by_tariff(self, tariff_id: int) -> List[TariffRule]:
        return self.session.query(TariffRule).filter(TariffRule.tariff_id == tariff_id).all()


class ClientRepository(IRepository[Client]):
    def __init__(self, session: Session):
        self.session = session
        self.model = Client

    def get_by_id(self, id: int) -> Optional[Client]:
        return self.session.query(Client).filter(Client.client_id == id).first()

    def get_all(self) -> List[Client]:
        return self.session.query(Client).all()

    def add(self, entity: Client) -> Client:
        if not entity.created_at:
            entity.created_at = datetime.now()
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: Client) -> Client:
        db_entity = self.get_by_id(entity.client_id)
        if db_entity:
            for field, value in entity.__dict__.items():
                if not field.startswith('_') and value is not None:
                    setattr(db_entity, field, value)
            self.session.commit()
            self.session.refresh(db_entity)
        return db_entity

    def delete(self, id: int) -> bool:
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.commit()
            return True
        return False

    def find_filtered(self, full_name: Optional[str] = None, email: Optional[str] = None, is_active: Optional[bool] = None) -> List[Client]:
        query = self.session.query(Client)
        if full_name:
            query = query.filter(Client.full_name.ilike(f"%{full_name}%"))
        if email:
            query = query.filter(Client.email.ilike(f"%{email}%"))
        if is_active is not None:
            query = query.filter(Client.is_active == is_active)
        return query.all()


class PhoneNumberRepository(IRepository[PhoneNumber]):
    def __init__(self, session: Session):
        self.session = session
        self.model = PhoneNumber

    def get_by_id(self, id: int) -> Optional[PhoneNumber]:
        return self.session.query(PhoneNumber).filter(PhoneNumber.number_id == id).first()

    def get_all(self) -> List[PhoneNumber]:
        return self.session.query(PhoneNumber).all()

    def add(self, entity: PhoneNumber) -> PhoneNumber:
        if not entity.created_at:
            entity.created_at = datetime.now()
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: PhoneNumber) -> PhoneNumber:
        db_entity = self.get_by_id(entity.number_id)
        if db_entity:
            for field, value in entity.__dict__.items():
                if not field.startswith('_') and value is not None:
                    setattr(db_entity, field, value)
            self.session.commit()
            self.session.refresh(db_entity)
        return db_entity

    def delete(self, id: int) -> bool:
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.commit()
            return True
        return False

    def find_by_client(self, client_id: int) -> List[PhoneNumber]:
        return self.session.query(PhoneNumber).filter(PhoneNumber.client_id == client_id).all()

    def find_by_number(self, phone_number: str) -> Optional[PhoneNumber]:
        return self.session.query(PhoneNumber).filter(PhoneNumber.phone_number == phone_number).first()


class CallRepository(IRepository[Call]):
    def __init__(self, session: Session):
        self.session = session
        self.model = Call

    def get_by_id(self, id: int) -> Optional[Call]:
        return self.session.query(Call).filter(Call.call_id == id).first()

    def get_all(self) -> List[Call]:
        return self.session.query(Call).all()

    def add(self, entity: Call) -> Call:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: Call) -> Call:
        db_entity = self.get_by_id(entity.call_id)
        if db_entity:
            for field, value in entity.__dict__.items():
                if not field.startswith('_') and value is not None:
                    setattr(db_entity, field, value)
            self.session.commit()
            self.session.refresh(db_entity)
        return db_entity

    def delete(self, id: int) -> bool:
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.commit()
            return True
        return False

    def find_by_caller(self, caller_number_id: int) -> List[Call]:
        return self.session.query(Call).filter(Call.caller_number_id == caller_number_id).all()

    def find_by_callee(self, callee_number_id: int) -> List[Call]:
        return self.session.query(Call).filter(Call.callee_number_id == callee_number_id).all()

    def find_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Call]:
        return self.session.query(Call).filter(
            Call.start_time >= start_date,
            Call.end_time <= end_date
        ).all()


class TransactionRepository(IRepository[Transaction]):
    def __init__(self, session: Session):
        self.session = session
        self.model = Transaction

    def get_by_id(self, id: int) -> Optional[Transaction]:
        return self.session.query(Transaction).filter(Transaction.transaction_id == id).first()

    def get_all(self) -> List[Transaction]:
        return self.session.query(Transaction).all()

    def add(self, entity: Transaction) -> Transaction:
        if not entity.created_at:
            entity.created_at = datetime.now()
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: Transaction) -> Transaction:
        db_entity = self.get_by_id(entity.transaction_id)
        if db_entity:
            for field, value in entity.__dict__.items():
                if not field.startswith('_') and value is not None:
                    setattr(db_entity, field, value)
            self.session.commit()
            self.session.refresh(db_entity)
        return db_entity

    def delete(self, id: int) -> bool:
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.commit()
            return True
        return False

    def find_by_phone_number(self, phone_number_id: int) -> List[Transaction]:
        return self.session.query(Transaction).filter(Transaction.phone_number_id == phone_number_id).all()

    def find_by_call(self, related_call_id: int) -> List[Transaction]:
        return self.session.query(Transaction).filter(Transaction.related_call_id == related_call_id).all()

    def find_by_type(self, transaction_type: str) -> List[Transaction]:
        return self.session.query(Transaction).filter(Transaction.transaction_type == transaction_type).all()


# ==================== RAW SQL REPOSITORIES ====================
# Реализации для режима DataMode.SQL с использованием text()

class AddressSQLRepository(IRepository[Address]):
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> Optional[Address]:
        result = self.session.execute(text("SELECT * FROM address WHERE address_id = :id"), {"id": id})
        row = result.fetchone()
        return Address(**row._mapping) if row else None

    def get_all(self) -> List[Address]:
        result = self.session.execute(text("SELECT * FROM address"))
        return [Address(**r._mapping) for r in result.fetchall()]

    def add(self, entity: Address) -> Address:
        self.session.execute(text("""
            INSERT INTO address (country, city, street, zip_code)
            VALUES (:country, :city, :street, :zip_code)
        """), {"country": entity.country, "city": entity.city, "street": entity.street, "zip_code": entity.zip_code})
        entity.address_id = self.session.execute(text("SELECT last_insert_rowid()")).scalar()
        self.session.commit()
        return entity

    def update(self, entity: Address) -> Address:
        self.session.execute(text("""
            UPDATE address SET country=:country, city=:city, street=:street, zip_code=:zip_code 
            WHERE address_id=:address_id
        """), {"address_id": entity.address_id, "country": entity.country, "city": entity.city, 
               "street": entity.street, "zip_code": entity.zip_code})
        self.session.commit()
        return entity

    def delete(self, id: int) -> bool:
        result = self.session.execute(text("DELETE FROM address WHERE address_id = :id"), {"id": id})
        self.session.commit()
        return result.rowcount > 0

    def find_filtered(self, country: Optional[str] = None, city: Optional[str] = None) -> List[Address]:
        sql, params = "SELECT * FROM address WHERE 1=1", {}
        if country:
            sql += " AND country LIKE :country"
            params["country"] = f"%{country}%"
        if city:
            sql += " AND city LIKE :city"
            params["city"] = f"%{city}%"
        result = self.session.execute(text(sql), params)
        return [Address(**r._mapping) for r in result.fetchall()]


class TariffSQLRepository(IRepository[Tariff]):
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> Optional[Tariff]:
        result = self.session.execute(text("SELECT * FROM tariffs WHERE tariff_id = :id"), {"id": id})
        return Tariff(**result.fetchone()._mapping) if (row := result.fetchone()) else None # Примечание: упростим ниже
        
    # Для краткости и избежания дублирования fetchone, используем стандартный паттерн:
    def get_by_id(self, id: int) -> Optional[Tariff]:
        result = self.session.execute(text("SELECT * FROM tariffs WHERE tariff_id = :id"), {"id": id})
        row = result.fetchone()
        return Tariff(**row._mapping) if row else None

    def get_all(self) -> List[Tariff]:
        result = self.session.execute(text("SELECT * FROM tariffs"))
        return [Tariff(**r._mapping) for r in result.fetchall()]

    def add(self, entity: Tariff) -> Tariff:
        self.session.execute(text("""
            INSERT INTO tariffs (tariff_name, description, monthly_fee, included_minutes, is_active)
            VALUES (:tariff_name, :description, :monthly_fee, :included_minutes, :is_active)
        """), {"tariff_name": entity.tariff_name, "description": entity.description, 
               "monthly_fee": entity.monthly_fee, "included_minutes": entity.included_minutes, "is_active": entity.is_active})
        entity.tariff_id = self.session.execute(text("SELECT last_insert_rowid()")).scalar()
        self.session.commit()
        return entity

    def update(self, entity: Tariff) -> Tariff:
        self.session.execute(text("""
            UPDATE tariffs SET tariff_name=:tariff_name, description=:description, monthly_fee=:monthly_fee, 
            included_minutes=:included_minutes, is_active=:is_active WHERE tariff_id=:tariff_id
        """), {"tariff_id": entity.tariff_id, "tariff_name": entity.tariff_name, "description": entity.description, 
               "monthly_fee": entity.monthly_fee, "included_minutes": entity.included_minutes, "is_active": entity.is_active})
        self.session.commit()
        return entity

    def delete(self, id: int) -> bool:
        result = self.session.execute(text("DELETE FROM tariffs WHERE tariff_id = :id"), {"id": id})
        self.session.commit()
        return result.rowcount > 0

    def find_filtered(self, tariff_name: Optional[str] = None, is_active: Optional[bool] = None) -> List[Tariff]:
        sql, params = "SELECT * FROM tariffs WHERE 1=1", {}
        if tariff_name:
            sql += " AND tariff_name LIKE :tariff_name"
            params["tariff_name"] = f"%{tariff_name}%"
        if is_active is not None:
            sql += " AND is_active = :is_active"
            params["is_active"] = is_active
        result = self.session.execute(text(sql), params)
        return [Tariff(**r._mapping) for r in result.fetchall()]


class TariffRuleSQLRepository(IRepository[TariffRule]):
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> Optional[TariffRule]:
        row = self.session.execute(text("SELECT * FROM tariffs_rule WHERE tariff_rule_id = :id"), {"id": id}).fetchone()
        return TariffRule(**row._mapping) if row else None

    def get_all(self) -> List[TariffRule]:
        result = self.session.execute(text("SELECT * FROM tariffs_rule"))
        return [TariffRule(**r._mapping) for r in result.fetchall()]

    def add(self, entity: TariffRule) -> TariffRule:
        self.session.execute(text("""
            INSERT INTO tariffs_rule (cost_per_min, currency, tariff_id, rule_type)
            VALUES (:cost_per_min, :currency, :tariff_id, :rule_type)
        """), {"cost_per_min": entity.cost_per_min, "currency": entity.currency, "tariff_id": entity.tariff_id, "rule_type": entity.rule_type})
        entity.tariff_rule_id = self.session.execute(text("SELECT last_insert_rowid()")).scalar()
        self.session.commit()
        return entity

    def update(self, entity: TariffRule) -> TariffRule:
        self.session.execute(text("""
            UPDATE tariffs_rule SET cost_per_min=:cost_per_min, currency=:currency, tariff_id=:tariff_id, rule_type=:rule_type 
            WHERE tariff_rule_id=:tariff_rule_id
        """), {"tariff_rule_id": entity.tariff_rule_id, "cost_per_min": entity.cost_per_min, 
               "currency": entity.currency, "tariff_id": entity.tariff_id, "rule_type": entity.rule_type})
        self.session.commit()
        return entity

    def delete(self, id: int) -> bool:
        result = self.session.execute(text("DELETE FROM tariffs_rule WHERE tariff_rule_id = :id"), {"id": id})
        self.session.commit()
        return result.rowcount > 0

    def find_by_tariff(self, tariff_id: int) -> List[TariffRule]:
        result = self.session.execute(text("SELECT * FROM tariffs_rule WHERE tariff_id = :tariff_id"), {"tariff_id": tariff_id})
        return [TariffRule(**r._mapping) for r in result.fetchall()]


class ClientSQLRepository(IRepository[Client]):
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> Optional[Client]:
        row = self.session.execute(text("SELECT * FROM clients WHERE client_id = :id"), {"id": id}).fetchone()
        return Client(**row._mapping) if row else None

    def get_all(self) -> List[Client]:
        result = self.session.execute(text("SELECT * FROM clients"))
        return [Client(**r._mapping) for r in result.fetchall()]

    def add(self, entity: Client) -> Client:
        self.session.execute(text("""
            INSERT INTO clients (full_name, email, created_at, is_active, other_contact, address)
            VALUES (:full_name, :email, :created_at, :is_active, :other_contact, :address)
        """), {"full_name": entity.full_name, "email": entity.email, "created_at": entity.created_at or datetime.now(), 
               "is_active": entity.is_active, "other_contact": entity.other_contact, "address": entity.address})
        entity.client_id = self.session.execute(text("SELECT last_insert_rowid()")).scalar()
        self.session.commit()
        return entity

    def update(self, entity: Client) -> Client:
        self.session.execute(text("""
            UPDATE clients SET full_name=:full_name, email=:email, is_active=:is_active, other_contact=:other_contact, address=:address 
            WHERE client_id=:client_id
        """), {"client_id": entity.client_id, "full_name": entity.full_name, "email": entity.email, 
               "is_active": entity.is_active, "other_contact": entity.other_contact, "address": entity.address})
        self.session.commit()
        return entity

    def delete(self, id: int) -> bool:
        result = self.session.execute(text("DELETE FROM clients WHERE client_id = :id"), {"id": id})
        self.session.commit()
        return result.rowcount > 0

    def find_filtered(self, full_name: Optional[str] = None, email: Optional[str] = None, is_active: Optional[bool] = None) -> List[Client]:
        sql, params = "SELECT * FROM clients WHERE 1=1", {}
        if full_name:
            sql += " AND full_name LIKE :full_name"; params["full_name"] = f"%{full_name}%"
        if email:
            sql += " AND email LIKE :email"; params["email"] = f"%{email}%"
        if is_active is not None:
            sql += " AND is_active = :is_active"; params["is_active"] = is_active
        result = self.session.execute(text(sql), params)
        return [Client(**r._mapping) for r in result.fetchall()]


class PhoneNumberSQLRepository(IRepository[PhoneNumber]):
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> Optional[PhoneNumber]:
        row = self.session.execute(text("SELECT * FROM phone_numbers WHERE number_id = :id"), {"id": id}).fetchone()
        return PhoneNumber(**row._mapping) if row else None

    def get_all(self) -> List[PhoneNumber]:
        result = self.session.execute(text("SELECT * FROM phone_numbers"))
        return [PhoneNumber(**r._mapping) for r in result.fetchall()]

    def add(self, entity: PhoneNumber) -> PhoneNumber:
        self.session.execute(text("""
            INSERT INTO phone_numbers (client_id, tariff_rule_id, phone_number, status, created_at)
            VALUES (:client_id, :tariff_rule_id, :phone_number, :status, :created_at)
        """), {"client_id": entity.client_id, "tariff_rule_id": entity.tariff_rule_id, "phone_number": entity.phone_number, 
               "status": entity.status, "created_at": entity.created_at or datetime.now()})
        entity.number_id = self.session.execute(text("SELECT last_insert_rowid()")).scalar()
        self.session.commit()
        return entity

    def update(self, entity: PhoneNumber) -> PhoneNumber:
        self.session.execute(text("""
            UPDATE phone_numbers SET client_id=:client_id, tariff_rule_id=:tariff_rule_id, phone_number=:phone_number, status=:status 
            WHERE number_id=:number_id
        """), {"number_id": entity.number_id, "client_id": entity.client_id, "tariff_rule_id": entity.tariff_rule_id, 
               "phone_number": entity.phone_number, "status": entity.status})
        self.session.commit()
        return entity

    def delete(self, id: int) -> bool:
        result = self.session.execute(text("DELETE FROM phone_numbers WHERE number_id = :id"), {"id": id})
        self.session.commit()
        return result.rowcount > 0

    def find_by_client(self, client_id: int) -> List[PhoneNumber]:
        result = self.session.execute(text("SELECT * FROM phone_numbers WHERE client_id = :client_id"), {"client_id": client_id})
        return [PhoneNumber(**r._mapping) for r in result.fetchall()]

    def find_by_number(self, phone_number: str) -> Optional[PhoneNumber]:
        row = self.session.execute(text("SELECT * FROM phone_numbers WHERE phone_number = :phone_number"), {"phone_number": phone_number}).fetchone()
        return PhoneNumber(**row._mapping) if row else None


class CallSQLRepository(IRepository[Call]):
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> Optional[Call]:
        row = self.session.execute(text("SELECT * FROM calls WHERE call_id = :id"), {"id": id}).fetchone()
        return Call(**row._mapping) if row else None

    def get_all(self) -> List[Call]:
        result = self.session.execute(text("SELECT * FROM calls"))
        return [Call(**r._mapping) for r in result.fetchall()]

    def add(self, entity: Call) -> Call:
        self.session.execute(text("""
            INSERT INTO calls (caller_number_id, callee_number_id, caller_external_number, callee_external_number, start_time, end_time, call_status)
            VALUES (:caller_number_id, :callee_number_id, :caller_external_number, :callee_external_number, :start_time, :end_time, :call_status)
        """), {"caller_number_id": entity.caller_number_id, "callee_number_id": entity.callee_number_id, 
               "caller_external_number": entity.caller_external_number, "callee_external_number": entity.callee_external_number, 
               "start_time": entity.start_time, "end_time": entity.end_time, "call_status": entity.call_status})
        entity.call_id = self.session.execute(text("SELECT last_insert_rowid()")).scalar()
        self.session.commit()
        return entity

    def update(self, entity: Call) -> Call:
        self.session.execute(text("""
            UPDATE calls SET caller_number_id=:caller_number_id, callee_number_id=:callee_number_id, caller_external_number=:caller_external_number, 
            callee_external_number=:callee_external_number, start_time=:start_time, end_time=:end_time, call_status=:call_status WHERE call_id=:call_id
        """), {"call_id": entity.call_id, "caller_number_id": entity.caller_number_id, "callee_number_id": entity.callee_number_id, 
               "caller_external_number": entity.caller_external_number, "callee_external_number": entity.callee_external_number, 
               "start_time": entity.start_time, "end_time": entity.end_time, "call_status": entity.call_status})
        self.session.commit()
        return entity

    def delete(self, id: int) -> bool:
        result = self.session.execute(text("DELETE FROM calls WHERE call_id = :id"), {"id": id})
        self.session.commit()
        return result.rowcount > 0

    def find_by_caller(self, caller_number_id: int) -> List[Call]:
        result = self.session.execute(text("SELECT * FROM calls WHERE caller_number_id = :caller_number_id"), {"caller_number_id": caller_number_id})
        return [Call(**r._mapping) for r in result.fetchall()]

    def find_by_callee(self, callee_number_id: int) -> List[Call]:
        result = self.session.execute(text("SELECT * FROM calls WHERE callee_number_id = :callee_number_id"), {"callee_number_id": callee_number_id})
        return [Call(**r._mapping) for r in result.fetchall()]

    def find_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Call]:
        result = self.session.execute(text("""
            SELECT * FROM calls WHERE start_time >= :start_date AND end_time <= :end_date
        """), {"start_date": start_date, "end_date": end_date})
        return [Call(**r._mapping) for r in result.fetchall()]


class TransactionSQLRepository(IRepository[Transaction]):
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> Optional[Transaction]:
        row = self.session.execute(text("SELECT * FROM transactions WHERE transaction_id = :id"), {"id": id}).fetchone()
        return Transaction(**row._mapping) if row else None

    def get_all(self) -> List[Transaction]:
        result = self.session.execute(text("SELECT * FROM transactions"))
        return [Transaction(**r._mapping) for r in result.fetchall()]

    def add(self, entity: Transaction) -> Transaction:
        self.session.execute(text("""
            INSERT INTO transactions (phone_number_id, amount, transaction_type, description, created_at, related_call_id)
            VALUES (:phone_number_id, :amount, :transaction_type, :description, :created_at, :related_call_id)
        """), {"phone_number_id": entity.phone_number_id, "amount": entity.amount, "transaction_type": entity.transaction_type, 
               "description": entity.description, "created_at": entity.created_at or datetime.now(), "related_call_id": entity.related_call_id})
        entity.transaction_id = self.session.execute(text("SELECT last_insert_rowid()")).scalar()
        self.session.commit()
        return entity

    def update(self, entity: Transaction) -> Transaction:
        self.session.execute(text("""
            UPDATE transactions SET phone_number_id=:phone_number_id, amount=:amount, transaction_type=:transaction_type, 
            description=:description, related_call_id=:related_call_id WHERE transaction_id=:transaction_id
        """), {"transaction_id": entity.transaction_id, "phone_number_id": entity.phone_number_id, "amount": entity.amount, 
               "transaction_type": entity.transaction_type, "description": entity.description, "related_call_id": entity.related_call_id})
        self.session.commit()
        return entity

    def delete(self, id: int) -> bool:
        result = self.session.execute(text("DELETE FROM transactions WHERE transaction_id = :id"), {"id": id})
        self.session.commit()
        return result.rowcount > 0

    def find_by_phone_number(self, phone_number_id: int) -> List[Transaction]:
        result = self.session.execute(text("SELECT * FROM transactions WHERE phone_number_id = :phone_number_id"), {"phone_number_id": phone_number_id})
        return [Transaction(**r._mapping) for r in result.fetchall()]

    def find_by_call(self, related_call_id: int) -> List[Transaction]:
        result = self.session.execute(text("SELECT * FROM transactions WHERE related_call_id = :related_call_id"), {"related_call_id": related_call_id})
        return [Transaction(**r._mapping) for r in result.fetchall()]

    def find_by_type(self, transaction_type: str) -> List[Transaction]:
        result = self.session.execute(text("SELECT * FROM transactions WHERE transaction_type = :transaction_type"), {"transaction_type": transaction_type})
        return [Transaction(**r._mapping) for r in result.fetchall()]


# ==================== FACTORY METHOD ====================

class RepositoryFactory:
    """
    Factory Method для создания репозиториев.
    Автоматически выбирает реализацию (ORM или Raw SQL) на основе конфигурации USE_MODE.
    """
    
    @staticmethod
    def get_address_repository(session: Session) -> IRepository[Address]:
        if USE_MODE == DataMode.ORM:
            return AddressRepository(session)
        return AddressSQLRepository(session)

    @staticmethod
    def get_tariff_repository(session: Session) -> IRepository[Tariff]:
        if USE_MODE == DataMode.ORM:
            return TariffRepository(session)
        return TariffSQLRepository(session)

    @staticmethod
    def get_tariff_rule_repository(session: Session) -> IRepository[TariffRule]:
        if USE_MODE == DataMode.ORM:
            return TariffRuleRepository(session)
        return TariffRuleSQLRepository(session)

    @staticmethod
    def get_client_repository(session: Session) -> IRepository[Client]:
        if USE_MODE == DataMode.ORM:
            return ClientRepository(session)
        return ClientSQLRepository(session)

    @staticmethod
    def get_phone_number_repository(session: Session) -> IRepository[PhoneNumber]:
        if USE_MODE == DataMode.ORM:
            return PhoneNumberRepository(session)
        return PhoneNumberSQLRepository(session)

    @staticmethod
    def get_call_repository(session: Session) -> IRepository[Call]:
        if USE_MODE == DataMode.ORM:
            return CallRepository(session)
        return CallSQLRepository(session)

    @staticmethod
    def get_transaction_repository(session: Session) -> IRepository[Transaction]:
        if USE_MODE == DataMode.ORM:
            return TransactionRepository(session)
        return TransactionSQLRepository(session)

    # Универсальный метод получения по строковому имени (как в примере-аналоге)
    @staticmethod
    def get_repository(repo_type: str, session: Session) -> IRepository[Any]:
        repositories = {
            'address': RepositoryFactory.get_address_repository,
            'tariff': RepositoryFactory.get_tariff_repository,
            'tariff_rule': RepositoryFactory.get_tariff_rule_repository,
            'client': RepositoryFactory.get_client_repository,
            'phone_number': RepositoryFactory.get_phone_number_repository,
            'call': RepositoryFactory.get_call_repository,
            'transaction': RepositoryFactory.get_transaction_repository,
        }

        if repo_type not in repositories:
            raise ValueError(f"Unknown repository type: {repo_type}")

        return repositories[repo_type](session)
