from sqlalchemy import Column, Integer, String, Numeric, Boolean, Date, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from pydantic import BaseModel, ConfigDict
from datetime import date, datetime
from typing import Optional
from server.database import Base

class UserDB(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="user")

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

#Модели таблиц
class Address(Base):
    __tablename__ = "address"

    address_id = Column(Integer, primary_key=True, index=True)
    country = Column(String)
    city = Column(String)
    street = Column(String)
    zip_code = Column(String)

    clients = relationship("Client", back_populates="address_obj")


class Tariff(Base):
    __tablename__ = "tariffs"

    tariff_id = Column(Integer, primary_key=True, index=True)
    tariff_name = Column(String)
    description = Column(Text)
    monthly_fee = Column(Numeric)
    included_minutes = Column(Integer)
    is_active = Column(Boolean, default=True)

    tariff_rules = relationship("TariffRule", back_populates="tariff")


class TariffRule(Base):
    __tablename__ = "tariffs_rule"

    tariff_rule_id = Column(Integer, primary_key=True, index=True)
    cost_per_min = Column(Numeric)
    currency = Column(String)
    tariff_id = Column(Integer, ForeignKey("tariffs.tariff_id"))
    rule_type = Column(String)

    tariff = relationship("Tariff", back_populates="tariff_rules")
    phone_numbers = relationship("PhoneNumber", back_populates="tariff_rule")


class Client(Base):
    __tablename__ = "clients"

    client_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String)
    email = Column(String)
    created_at = Column(DateTime)
    is_active = Column(Boolean, default=True)
    other_contact = Column(String)
    address = Column(Integer, ForeignKey("address.address_id"))

    address_obj = relationship("Address", back_populates="clients")
    phone_numbers = relationship("PhoneNumber", back_populates="client")


class PhoneNumber(Base):
    __tablename__ = "phone_numbers"

    number_id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.client_id"))
    tariff_rule_id = Column(Integer, ForeignKey("tariffs_rule.tariff_rule_id"))
    phone_number = Column(String)
    status = Column(String)
    created_at = Column(DateTime)

    client = relationship("Client", back_populates="phone_numbers")
    tariff_rule = relationship("TariffRule", back_populates="phone_numbers")
    calls_as_caller = relationship("Call", foreign_keys="Call.caller_number_id", back_populates="caller_number")
    calls_as_callee = relationship("Call", foreign_keys="Call.callee_number_id", back_populates="callee_number")
    transactions = relationship("Transaction", back_populates="phone_number")


class Call(Base):
    __tablename__ = "calls"

    call_id = Column(Integer, primary_key=True, index=True)
    caller_number_id = Column(Integer, ForeignKey("phone_numbers.number_id"))
    callee_number_id = Column(Integer, ForeignKey("phone_numbers.number_id"))
    caller_external_number = Column(String)
    callee_external_number = Column(String)
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    call_status = Column(String)

    caller_number = relationship("PhoneNumber", foreign_keys=[caller_number_id], back_populates="calls_as_caller")
    callee_number = relationship("PhoneNumber", foreign_keys=[callee_number_id], back_populates="calls_as_callee")
    transactions = relationship("Transaction", back_populates="related_call")


class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id = Column(Integer, primary_key=True, index=True)
    phone_number_id = Column(Integer, ForeignKey("phone_numbers.number_id"))
    amount = Column(Numeric)
    transaction_type = Column(String)
    description = Column(Text)
    created_at = Column(DateTime)
    related_call_id = Column(Integer, ForeignKey("calls.call_id"), nullable=True)

    phone_number = relationship("PhoneNumber", back_populates="transactions")
    related_call = relationship("Call", back_populates="transactions")


# Pydantic схемы для API
### Address
class AddressCreate(BaseModel):
    country: str
    city: str
    street: str
    zip_code: str


class AddressUpdate(BaseModel):
    country: Optional[str] = None
    city: Optional[str] = None
    street: Optional[str] = None
    zip_code: Optional[str] = None


class AddressResponse(AddressCreate):
    address_id: int

    class Config:
        from_attributes = True


### Tariff
class TariffCreate(BaseModel):
    tariff_name: str
    description: str
    monthly_fee: float
    included_minutes: int
    is_active: bool = True


class TariffUpdate(BaseModel):
    tariff_name: Optional[str] = None
    description: Optional[str] = None
    monthly_fee: Optional[float] = None
    included_minutes: Optional[int] = None
    is_active: Optional[bool] = None


class TariffResponse(TariffCreate):
    tariff_id: int

    class Config:
        from_attributes = True


### TariffRule
class TariffRuleCreate(BaseModel):
    cost_per_min: float
    currency: str
    tariff_id: int
    rule_type: str


class TariffRuleUpdate(BaseModel):
    cost_per_min: Optional[float] = None
    currency: Optional[str] = None
    tariff_id: Optional[int] = None
    rule_type: Optional[str] = None


class TariffRuleResponse(TariffRuleCreate):
    tariff_rule_id: int

    class Config:
        from_attributes = True


### Client
class ClientCreate(BaseModel):
    full_name: str
    email: str
    other_contact: Optional[str] = None
    address: int  # FK к address_id


class ClientUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    other_contact: Optional[str] = None
    is_active: Optional[bool] = None
    address: Optional[int] = None


class ClientResponse(ClientCreate):
    client_id: int
    created_at: datetime
    is_active: bool

    class Config:
        from_attributes = True


### PhoneNumber
class PhoneNumberCreate(BaseModel):
    client_id: int
    tariff_rule_id: int
    phone_number: str
    status: str


class PhoneNumberUpdate(BaseModel):
    client_id: Optional[int] = None
    tariff_rule_id: Optional[int] = None
    phone_number: Optional[str] = None
    status: Optional[str] = None


class PhoneNumberResponse(PhoneNumberCreate):
    number_id: int
    created_at: datetime

    class Config:
        from_attributes = True


### Call
class CallCreate(BaseModel):
    caller_number_id: int
    callee_number_id: int
    caller_external_number: Optional[str] = None
    callee_external_number: Optional[str] = None
    start_time: datetime
    end_time: datetime
    call_status: str


class CallUpdate(BaseModel):
    caller_number_id: Optional[int] = None
    callee_number_id: Optional[int] = None
    caller_external_number: Optional[str] = None
    callee_external_number: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    call_status: Optional[str] = None


class CallResponse(CallCreate):
    call_id: int

    class Config:
        from_attributes = True


### Transaction
class TransactionCreate(BaseModel):
    phone_number_id: int
    amount: float
    transaction_type: str
    description: Optional[str] = None
    related_call_id: Optional[int] = None


class TransactionUpdate(BaseModel):
    phone_number_id: Optional[int] = None
    amount: Optional[float] = None
    transaction_type: Optional[str] = None
    description: Optional[str] = None
    related_call_id: Optional[int] = None


class TransactionResponse(TransactionCreate):
    transaction_id: int
    created_at: datetime

    class Config:
        from_attributes = True