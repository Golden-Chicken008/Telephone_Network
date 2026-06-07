<<<<<<< Updated upstream
# tests/test_repositories.py
import pytest
from datetime import datetime, date
from server.repositories import (
    ORMAddressRepository, SQLAddressRepository,
    ORMTariffRepository, SQLTariffRepository,
    ORMTariffRuleRepository, SQLTariffRuleRepository,
    ORMClientRepository, SQLClientRepository,
    ORMPhoneNumberRepository, SQLPhoneNumberRepository,
    ORMCallRepository, SQLCallRepository,
    ORMTransactionRepository, SQLTransactionRepository
)
=======
﻿import pytest
from datetime import datetime, timedelta
from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker

# Импорты из вашего файла и предполагаемые импорты моделей
# Убедитесь, что Base экспортируется из server.models, или используйте metadata ваших моделей
>>>>>>> Stashed changes
from server.models import (
    Address, Tariff, TariffRule, Client, 
    PhoneNumber, Call, Transaction
)
# Если в server.models есть Base, раскомментируйте строку ниже:
# from server.models import Base 

from server.repositories import ( # Замените на реальное имя файла, где лежат классы
    AddressRepository, AddressSQLRepository,
    TariffRepository, TariffSQLRepository,
    TariffRuleRepository, TariffRuleSQLRepository,
    ClientRepository, ClientSQLRepository,
    PhoneNumberRepository, PhoneNumberSQLRepository,
    CallRepository, CallSQLRepository,
    TransactionRepository, TransactionSQLRepository,
    RepositoryFactory
)

# ==================== FIXTURES ====================

@pytest.fixture(scope="function")
def db_engine():
    """Создает движок SQLite в памяти для каждого теста"""
    engine = create_engine("sqlite:///:memory:", echo=False)
    
    # Создаем таблицы. Если у вас есть Base в server.models, используйте Base.metadata.create_all(engine)
    # Здесь используется универсальный способ через metadata импортированных моделей
    metadata = MetaData()
    for model in (Address, Tariff, TariffRule, Client, PhoneNumber, Call, Transaction):
        model.metadata.create_all(engine)
        
    yield engine
    
    # Очистка после теста
    metadata.drop_all(engine)

@pytest.fixture(scope="function")
def db_session(db_engine):
    """Предоставляет сессию базы данных для теста"""
    Session = sessionmaker(bind=db_engine)
    session = Session()
    yield session
    session.rollback()
    session.close()

# ==================== HELPERS ====================

def create_test_address():
    return Address(country="Russia", city="Moscow", street="Tverskaya", zip_code="125009")

def create_test_tariff():
    return Tariff(tariff_name="Test Tariff", description="Test Desc", monthly_fee=500.0, included_minutes=100, is_active=True)

def create_test_tariff_rule(tariff_id: int):
    return TariffRule(cost_per_min=2.5, currency="RUB", tariff_id=tariff_id, rule_type="standard")

def create_test_client():
    return Client(full_name="Ivan Ivanov", email="ivan@test.com", is_active=True)

def create_test_phone_number(client_id: int, tariff_rule_id: int):
    return PhoneNumber(client_id=client_id, tariff_rule_id=tariff_rule_id, phone_number="+79991234567", status="active")

def create_test_call(caller_id: int, callee_id: int):
    now = datetime.now()
    return Call(
        caller_number_id=caller_id, callee_number_id=callee_id,
        caller_external_number="+79990000000", callee_external_number="+79991111111",
        start_time=now, end_time=now + timedelta(minutes=5), call_status="completed"
    )

def create_test_transaction(phone_number_id: int, call_id: int):
    return Transaction(
        phone_number_id=phone_number_id, amount=150.0, transaction_type="charge",
        description="Call charge", related_call_id=call_id
    )

# ==================== ADDRESS TESTS (4) ====================

def test_address_orm_crud(db_session):
    repo = AddressRepository(db_session)
    entity = create_test_address()
    
    # Add & Get
    added = repo.add(entity)
    assert added.address_id is not None
    assert repo.get_by_id(added.address_id).city == "Moscow"
    
    # Update
    added.city = "St. Petersburg"
    updated = repo.update(added)
    assert updated.city == "St. Petersburg"
    
    # Delete
    assert repo.delete(added.address_id) is True
    assert repo.get_by_id(added.address_id) is None

def test_address_orm_find_filtered(db_session):
    repo = AddressRepository(db_session)
    repo.add(Address(country="Russia", city="Moscow", street="A", zip_code="1"))
    repo.add(Address(country="Russia", city="Kazan", street="B", zip_code="2"))
    
    results = repo.find_filtered(country="Russia", city="moscow") # ilike check
    assert len(results) == 1
    assert results[0].city == "Moscow"

def test_address_sql_crud(db_session):
    repo = AddressSQLRepository(db_session)
    entity = create_test_address()
    
    added = repo.add(entity)
    assert added.address_id is not None
    assert repo.get_by_id(added.address_id).country == "Russia"
    
    added.country = "Belarus"
    repo.update(added)
    assert repo.get_by_id(added.address_id).country == "Belarus"
    
    assert repo.delete(added.address_id) is True

def test_address_delete_non_existent(db_session):
    repo = AddressRepository(db_session)
    assert repo.delete(99999) is False

# ==================== TARIFF TESTS (4) ====================

def test_tariff_orm_crud(db_session):
    repo = TariffRepository(db_session)
    entity = create_test_tariff()
    
    added = repo.add(entity)
    assert repo.get_by_id(added.tariff_id).monthly_fee == 500.0
    
    added.monthly_fee = 600.0
    repo.update(added)
    assert repo.get_by_id(added.tariff_id).monthly_fee == 600.0
    
    assert repo.delete(added.tariff_id) is True

def test_tariff_orm_find_filtered(db_session):
    repo = TariffRepository(db_session)
    repo.add(Tariff(tariff_name="Pro", description="D", monthly_fee=100, included_minutes=10, is_active=True))
    repo.add(Tariff(tariff_name="Basic", description="D", monthly_fee=50, included_minutes=5, is_active=False))
    
    assert len(repo.find_filtered(is_active=True)) == 1
    assert len(repo.find_filtered(tariff_name="pro")) == 1 # ilike check

def test_tariff_sql_crud(db_session):
    repo = TariffSQLRepository(db_session)
    entity = create_test_tariff()
    added = repo.add(entity)
    assert repo.get_by_id(added.tariff_id).tariff_name == "Test Tariff"
    assert repo.delete(added.tariff_id) is True

def test_tariff_get_all(db_session):
    repo = TariffRepository(db_session)
    repo.add(create_test_tariff())
    repo.add(create_test_tariff())
    assert len(repo.get_all()) == 2

# ==================== TARIFF RULE TESTS (4) ====================

def test_tariff_rule_orm_crud(db_session):
    tariff_repo = TariffRepository(db_session)
    rule_repo = TariffRuleRepository(db_session)
    
    tariff = tariff_repo.add(create_test_tariff())
    rule = create_test_tariff_rule(tariff.tariff_id)
    
    added = rule_repo.add(rule)
    assert added.tariff_rule_id is not None
    
    added.cost_per_min = 3.0
    rule_repo.update(added)
    assert rule_repo.get_by_id(added.tariff_rule_id).cost_per_min == 3.0
    
    assert rule_repo.delete(added.tariff_rule_id) is True

def test_tariff_rule_find_by_tariff(db_session):
    tariff_repo = TariffRepository(db_session)
    rule_repo = TariffRuleRepository(db_session)
    
    tariff = tariff_repo.add(create_test_tariff())
    rule_repo.add(create_test_tariff_rule(tariff.tariff_id))
    rule_repo.add(create_test_tariff_rule(tariff.tariff_id))
    
    rules = rule_repo.find_by_tariff(tariff.tariff_id)
    assert len(rules) == 2

<<<<<<< Updated upstream

# ==================== CLIENT REPOSITORY ====================

@pytest.fixture(params=[ORMClientRepository, SQLClientRepository])
def client_repo(request):
    return request.param()


@pytest.fixture
def sample_address(address_repo):
    return address_repo.add(Address(country="Russia", city="Moscow", street="Main", zip_code="101000"))


def test_client_add_and_get(client_repo, sample_address):
    client = Client(
        full_name="������ �.�.", email="ivanov@mail.ru",
        created_at=datetime.now(), is_active=True,
        other_contact="+79001234567", address=sample_address.address_id
    )
    added = client_repo.add(client)
    assert added.client_id is not None
    found = client_repo.get_by_id(added.client_id)
    assert found.full_name == "������ �.�."


def test_client_update(client_repo, sample_address):
    client = client_repo.add(Client(
        full_name="Test", email="test@mail.ru",
        created_at=datetime.now(), is_active=True,
        other_contact="", address=sample_address.address_id
    ))
    client.full_name = "Updated Name"
    client_repo.update(client)
    assert client_repo.get_by_id(client.client_id).full_name == "Updated Name"


def test_client_delete(client_repo, sample_address):
    client = client_repo.add(Client(
        full_name="Del", email="del@mail.ru",
        created_at=datetime.now(), is_active=False,
        other_contact="", address=sample_address.address_id
    ))
    assert client_repo.delete(client.client_id) is True
    assert client_repo.get_by_id(client.client_id) is None


def test_client_filter(client_repo, sample_address):
    client_repo.add(Client(full_name="���� ��������", email="anna@mail.ru", created_at=datetime.now(), is_active=True, other_contact="", address=sample_address.address_id))
    client_repo.add(Client(full_name="����� ������", email="boris@mail.ru", created_at=datetime.now(), is_active=True, other_contact="", address=sample_address.address_id))
    client_repo.add(Client(full_name="����� �������", email="olga@mail.ru", created_at=datetime.now(), is_active=False, other_contact="", address=sample_address.address_id))
    
    res = client_repo.find_filtered(full_name="����")
    assert len(res) == 1
=======
def test_tariff_rule_sql_crud(db_session):
    tariff_repo = TariffSQLRepository(db_session)
    rule_repo = TariffRuleSQLRepository(db_session)
    
    tariff = tariff_repo.add(create_test_tariff())
    rule = create_test_tariff_rule(tariff.tariff_id)
>>>>>>> Stashed changes
    
    added = rule_repo.add(rule)
    assert rule_repo.get_by_id(added.tariff_rule_id).currency == "RUB"

def test_tariff_rule_get_by_id_none(db_session):
    repo = TariffRuleRepository(db_session)
    assert repo.get_by_id(9999) is None

# ==================== CLIENT TESTS (5) ====================

def test_client_orm_add_sets_created_at(db_session):
    repo = ClientRepository(db_session)
    client = create_test_client()
    assert client.created_at is None
    
    added = repo.add(client)
    assert added.created_at is not None
    assert isinstance(added.created_at, datetime)

def test_client_orm_update(db_session):
    repo = ClientRepository(db_session)
    client = repo.add(create_test_client())
    
    client.full_name = "Petr Petrov"
    updated = repo.update(client)
    assert updated.full_name == "Petr Petrov"

def test_client_orm_find_filtered(db_session):
    repo = ClientRepository(db_session)
    repo.add(Client(full_name="Ivan", email="i@a.com", is_active=True))
    repo.add(Client(full_name="Petr", email="p@b.com", is_active=False))
    
    assert len(repo.find_filtered(full_name="ivan", is_active=True)) == 1
    assert len(repo.find_filtered(email="b.com")) == 1

def test_client_sql_add_sets_created_at(db_session):
    repo = ClientSQLRepository(db_session)
    client = create_test_client()
    added = repo.add(client)
    assert added.created_at is not None

def test_client_delete(db_session):
    repo = ClientRepository(db_session)
    client = repo.add(create_test_client())
    assert repo.delete(client.client_id) is True
    assert repo.get_by_id(client.client_id) is None

# ==================== PHONE NUMBER TESTS (5) ====================

def test_phone_number_orm_crud(db_session):
    client_repo = ClientRepository(db_session)
    tariff_repo = TariffRepository(db_session)
    repo = PhoneNumberRepository(db_session)
    
    client = client_repo.add(create_test_client())
    tariff = tariff_repo.add(create_test_tariff())
    rule = TariffRuleRepository(db_session).add(create_test_tariff_rule(tariff.tariff_id))
    
    phone = create_test_phone_number(client.client_id, rule.tariff_rule_id)
    added = repo.add(phone)
    
    assert added.number_id is not None
    assert repo.get_by_id(added.number_id).status == "active"
    
    added.status = "blocked"
    repo.update(added)
    assert repo.get_by_id(added.number_id).status == "blocked"
    
    assert repo.delete(added.number_id) is True

def test_phone_number_find_by_client(db_session):
    client_repo = ClientRepository(db_session)
    tariff_repo = TariffRepository(db_session)
    repo = PhoneNumberRepository(db_session)
    
    client = client_repo.add(create_test_client())
    rule = TariffRuleRepository(db_session).add(create_test_tariff_rule(tariff_repo.add(create_test_tariff()).tariff_id))
    
    repo.add(create_test_phone_number(client.client_id, rule.tariff_rule_id))
    repo.add(create_test_phone_number(client.client_id, rule.tariff_rule_id))
    
    assert len(repo.find_by_client(client.client_id)) == 2

def test_phone_number_find_by_number(db_session):
    client_repo = ClientRepository(db_session)
    tariff_repo = TariffRepository(db_session)
    repo = PhoneNumberRepository(db_session)
    
    client = client_repo.add(create_test_client())
    rule = TariffRuleRepository(db_session).add(create_test_tariff_rule(tariff_repo.add(create_test_tariff()).tariff_id))
    
    phone = create_test_phone_number(client.client_id, rule.tariff_rule_id)
    repo.add(phone)
    
    found = repo.find_by_number("+79991234567")
    assert found is not None
    assert found.client_id == client.client_id

def test_phone_number_sql_crud(db_session):
    client_repo = ClientSQLRepository(db_session)
    tariff_repo = TariffSQLRepository(db_session)
    repo = PhoneNumberSQLRepository(db_session)
    
    client = client_repo.add(create_test_client())
    rule = TariffRuleSQLRepository(db_session).add(create_test_tariff_rule(tariff_repo.add(create_test_tariff()).tariff_id))
    
    phone = create_test_phone_number(client.client_id, rule.tariff_rule_id)
    added = repo.add(phone)
    assert repo.get_by_id(added.number_id).phone_number == "+79991234567"

def test_phone_number_auto_created_at(db_session):
    repo = PhoneNumberRepository(db_session)
    # Минимальный мок для теста, в реальности нужны client_id и tariff_rule_id
    phone = PhoneNumber(client_id=1, tariff_rule_id=1, phone_number="123", status="a")
    added = repo.add(phone)
    assert added.created_at is not None

# ==================== CALL TESTS (5) ====================

def test_call_orm_crud(db_session):
    # Упрощенная подготовка данных
    repo = CallRepository(db_session)
    call = create_test_call(1, 2)
    
    added = repo.add(call)
    assert added.call_id is not None
    assert repo.get_by_id(added.call_id).call_status == "completed"
    
    added.call_status = "failed"
    repo.update(added)
    assert repo.get_by_id(added.call_id).call_status == "failed"
    
    assert repo.delete(added.call_id) is True

def test_call_find_by_caller_and_callee(db_session):
    repo = CallRepository(db_session)
    repo.add(create_test_call(10, 20))
    repo.add(create_test_call(10, 30))
    repo.add(create_test_call(40, 10))
    
    assert len(repo.find_by_caller(10)) == 2
    assert len(repo.find_by_callee(10)) == 1

def test_call_find_by_date_range(db_session):
    repo = CallRepository(db_session)
    now = datetime.now()
    
    call1 = create_test_call(1, 2)
    call1.start_time = now - timedelta(days=2)
    call1.end_time = now - timedelta(days=2, minutes=-5)
    
    call2 = create_test_call(1, 2)
    call2.start_time = now
    call2.end_time = now + timedelta(minutes=5)
    
    repo.add(call1)
    repo.add(call2)
    
    results = repo.find_by_date_range(now - timedelta(days=1), now + timedelta(days=1))
    assert len(results) == 1
    assert results[0].call_id == call2.call_id

def test_call_sql_crud(db_session):
    repo = CallSQLRepository(db_session)
    call = create_test_call(1, 2)
    added = repo.add(call)
    assert repo.get_by_id(added.call_id).caller_external_number == "+79990000000"

def test_call_get_all_empty(db_session):
    repo = CallRepository(db_session)
    assert len(repo.get_all()) == 0

# ==================== TRANSACTION TESTS (5) ====================

def test_transaction_orm_crud(db_session):
    repo = TransactionRepository(db_session)
    transaction = create_test_transaction(1, 1)
    
    added = repo.add(transaction)
    assert added.transaction_id is not None
    
    added.amount = 200.0
    repo.update(added)
    assert repo.get_by_id(added.transaction_id).amount == 200.0
    
    assert repo.delete(added.transaction_id) is True

def test_transaction_find_by_phone_and_call(db_session):
    repo = TransactionRepository(db_session)
    repo.add(create_test_transaction(5, 10))
    repo.add(create_test_transaction(5, 11))
    repo.add(create_test_transaction(6, 10))
    
    assert len(repo.find_by_phone_number(5)) == 2
    assert len(repo.find_by_call(10)) == 2

def test_transaction_find_by_type(db_session):
    repo = TransactionRepository(db_session)
    repo.add(Transaction(phone_number_id=1, amount=10, transaction_type="charge", description="D1"))
    repo.add(Transaction(phone_number_id=1, amount=10, transaction_type="refund", description="D2"))
    
    assert len(repo.find_by_type("charge")) == 1
    assert len(repo.find_by_type("refund")) == 1

def test_transaction_sql_auto_created_at(db_session):
    repo = TransactionSQLRepository(db_session)
    transaction = Transaction(phone_number_id=1, amount=10, transaction_type="test", description="test")
    added = repo.add(transaction)
    assert added.created_at is not None

def test_transaction_update_non_existent(db_session):
    repo = TransactionRepository(db_session)
    fake_trans = Transaction(transaction_id=9999, phone_number_id=1, amount=10, transaction_type="x", description="x")
    result = repo.update(fake_trans)
    # В текущей реализации update возвращает db_entity, который будет None, если не найден
    assert result is None

# ==================== FACTORY TESTS (4) ====================

def test_factory_get_orm_repository(monkeypatch, db_session):
    monkeypatch.setattr("server.repositories.USE_MODE", "ORM") # Укажите правильный путь к config
    repo = RepositoryFactory.get_repository("address", db_session)
    assert isinstance(repo, AddressRepository)

def test_factory_get_sql_repository(monkeypatch, db_session):
    monkeypatch.setattr("server.repositories.USE_MODE", "SQL")
    repo = RepositoryFactory.get_repository("client", db_session)
    assert isinstance(repo, ClientSQLRepository)

def test_factory_get_by_specific_method(db_session):
    repo = RepositoryFactory.get_client_repository(db_session)
    # По умолчанию, если USE_MODE не задан или ORM, вернется ORM репозиторий
    assert isinstance(repo, (ClientRepository, ClientSQLRepository))

def test_factory_invalid_repository_type(db_session):
    with pytest.raises(ValueError, match="Unknown repository type"):
        RepositoryFactory.get_repository("invalid_type", db_session)

# ==================== EDGE CASES (4) ====================

def test_update_with_none_values_ignored(db_session):
    """Проверка, что update игнорирует поля со значением None и поля, начинающиеся с '_'"""
    repo = ClientRepository(db_session)
    client = repo.add(create_test_client())
    
    # Пытаемся обновить, передавая None и приватное поле
    client.full_name = None
    client._private_field = "secret"
    client.email = "new@test.com"
    
    updated = repo.update(client)
    # full_name не должен был измениться на None, так как value is not None
    assert updated.full_name == "Ivan Ivanov"
    assert updated.email == "new@test.com"

def test_sql_delete_non_existent(db_session):
    repo = AddressSQLRepository(db_session)
    assert repo.delete(99999) is False

def test_orm_get_all_empty(db_session):
    repo = TariffRepository(db_session)
    assert repo.get_all() == []

def test_sql_get_by_id_none(db_session):
    repo = PhoneNumberSQLRepository(db_session)
    assert repo.get_by_id(9999) is None