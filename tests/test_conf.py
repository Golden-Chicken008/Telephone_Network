# tests/test_conf.py
import pytest
from server.database import SessionLocal
from server.models import (
    Address, Tariff, TariffRule, Client, 
    PhoneNumber, Call, Transaction
)


@pytest.fixture(scope="function", autouse=True)
def clean_database():
    """Автоматически очищает все таблицы перед каждым тестом."""
    db = SessionLocal()
    try:
        # Удаляем в правильном порядке (из-за внешних ключей)
        db.query(Transaction).delete()
        db.query(Call).delete()
        db.query(PhoneNumber).delete()
        db.query(Client).delete()
        db.query(TariffRule).delete()
        db.query(Tariff).delete()
        db.query(Address).delete()
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()
    yield
