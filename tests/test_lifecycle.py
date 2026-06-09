import pytest
from datetime import datetime, timedelta
from server.models import (
    Address, Tariff, TariffRule, Client,
    PhoneNumber, Call, Transaction
)
from server.repositories import (
    AddressRepository, TariffRepository, TariffRuleRepository,
    ClientRepository, PhoneNumberRepository, CallRepository, TransactionRepository
)
from server.auth import get_password_hash, create_access_token
from jose import jwt
from server.config import SECRET_KEY, ALGORITHM
from server.database import SessionLocal, Base, engine

# Добавляем фикстуру db_session, если её нет в conftest.py
@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
        # Очистка таблиц для изоляции тестов
        with engine.connect() as conn:
            for table in reversed(Base.metadata.sorted_tables):
                conn.execute(table.delete())
            conn.commit()


class TestFullClientLifecycle:
    """
    Сквозной тест, проверяющий взаимодействие всех репозиториев
    в рамках одного бизнес-сценария.
    """
    @pytest.fixture(autouse=True)
    def setup_repositories(self, db_session):
        # Для сквозного теста используем ORM-репозитории 
        # db_session автоматически предоставляет настроенную сессию тестовой БД
        self.address_repo = AddressRepository(db_session)
        self.tariff_repo = TariffRepository(db_session)
        self.tariff_rule_repo = TariffRuleRepository(db_session)
        self.client_repo = ClientRepository(db_session)
        self.phone_repo = PhoneNumberRepository(db_session)
        self.call_repo = CallRepository(db_session)
        self.transaction_repo = TransactionRepository(db_session)

    def test_full_lifecycle_from_onboarding_to_billing(self):
        # ==========================================================
        # ЭТАП 0: Имитация авторизации администратора (системы)
        # ==========================================================
        admin_token = create_access_token({"sub": "admin", "role": "manager"})
        payload = jwt.decode(admin_token, SECRET_KEY, algorithms=[ALGORITHM])
        assert payload["sub"] == "admin"

        # ==========================================================
        # ЭТАП 1: Настройка тарифного плана
        # ==========================================================
        tariff = Tariff(
            tariff_name="Бизнес Старт", 
            description="Тариф для малого бизнеса",
            monthly_fee=1000.0, 
            included_minutes=0, 
            is_active=True
        )
        added_tariff = self.tariff_repo.add(tariff)
        assert added_tariff.tariff_id is not None

        rule = TariffRule(
            cost_per_min=3.5, 
            currency="RUB",
            tariff_id=added_tariff.tariff_id, 
            rule_type="local"
        )
        added_rule = self.tariff_rule_repo.add(rule)
        assert added_rule.tariff_rule_id is not None

        # ==========================================================
        # ЭТАП 2: Регистрация клиента и его адреса
        # ==========================================================
        address = Address(country="Russia", city="Москва", street="Тверская", zip_code="125009")
        added_address = self.address_repo.add(address)
        assert added_address.address_id is not None

        client = Client(
            full_name="ООО 'Ромашка'", 
            email="info@romashka.test",
            created_at=datetime.now(), 
            is_active=True,
            other_contact="+74951234567", 
            address=added_address.address_id
        )
        added_client = self.client_repo.add(client)
        assert added_client.client_id is not None

        # ==========================================================
        # ЭТАП 3: Выделение телефонного номера
        # ==========================================================
        phone = PhoneNumber(
            client_id=added_client.client_id,
            tariff_rule_id=added_rule.tariff_rule_id,
            phone_number="+79991112233", 
            status="active",
            created_at=datetime.now()
        )
        added_phone = self.phone_repo.add(phone)
        assert added_phone.number_id is not None

        # ==========================================================
        # ЭТАП 4: Совершение звонка (использование услуги)
        # ==========================================================
        start_time = datetime(2024, 10, 25, 10, 0, 0)
        end_time = datetime(2024, 10, 25, 10, 10, 0) # Длительность: 10 минут
        
        call = Call(
            caller_number_id=added_phone.number_id,
            callee_number_id=added_phone.number_id, # Для упрощения звоним сами себе или на тестовый номер
            caller_external_number="+79991112233",
            callee_external_number="+79998887766",
            start_time=start_time,
            end_time=end_time,
            call_status="completed"
        )
        added_call = self.call_repo.add(call)
        assert added_call.call_id is not None

        # ==========================================================
        # ЭТАП 5: Биллинг (Списание средств за звонок)
        # ==========================================================
        # Расчет стоимости: 10 минут * 3.5 руб/мин = 35.0 руб
        call_duration_minutes = (end_time - start_time).total_seconds() / 60
        
        # ИСПРАВЛЕНИЕ: Явное приведение Decimal к float для корректного умножения
        expected_charge = call_duration_minutes * float(added_rule.cost_per_min)

        transaction = Transaction(
            phone_number_id=added_phone.number_id,
            amount=expected_charge, 
            transaction_type="charge",
            description=f"Списание за звонок {added_call.call_id}", 
            created_at=datetime.now()
        )
        added_transaction = self.transaction_repo.add(transaction)
        assert added_transaction.transaction_id is not None

        # ==========================================================
        # ЭТАП 6: Сквозная проверка целостности данных (Assertions)
        # ==========================================================
         
        # 1. Проверяем, что номер телефона корректно ссылается на клиента и тариф
        found_phone = self.phone_repo.get_by_id(added_phone.number_id)
        assert found_phone.client_id == added_client.client_id
        assert found_phone.tariff_rule_id == added_rule.tariff_rule_id
        assert found_phone.phone_number == "+79991112233"

        # 2. Проверяем, что звонок привязан к этому номеру
        found_call = self.call_repo.get_by_id(added_call.call_id)
        assert found_call.caller_number_id == added_phone.number_id
        assert found_call.call_status == "completed"

        # 3. Проверяем, что транзакция создана для этого номера и сумма верна
        found_transactions = self.transaction_repo.find_by_phone_number(added_phone.number_id)
        assert len(found_transactions) == 1
        
        found_trans = found_transactions[0]
        # ИСПРАВЛЕНИЕ: Приведение к float для безопасного сравнения с float-литералом
        assert float(found_trans.amount) == 35.0
        assert found_trans.transaction_type == "charge"
        assert str(added_call.call_id) in found_trans.description # Связь описания с ID звонка

        # 4. Проверяем фильтрацию клиента по имени (убеждаемся, что данные не затерлись)
        found_clients = self.client_repo.find_filtered(full_name="Ромашка")
        assert len(found_clients) == 1
        assert found_clients[0].email == "info@romashka.test"