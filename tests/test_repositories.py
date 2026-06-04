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
from server.models import (
    Address, Tariff, TariffRule, Client, 
    PhoneNumber, Call, Transaction
)


# ==================== ADDRESS REPOSITORY ====================

@pytest.fixture(params=[ORMAddressRepository, SQLAddressRepository])
def address_repo(request):
    return request.param()


def test_address_add_and_get(address_repo):
    addr = Address(country="Russia", city="Moscow", street="Lenina", zip_code="101000")
    added = address_repo.add(addr)
    assert added.address_id is not None
    found = address_repo.get_by_id(added.address_id)
    assert found.city == "Moscow"


def test_address_update(address_repo):
    addr = address_repo.add(Address(country="Russia", city="SPB", street="Nevsky", zip_code="190000"))
    addr.city = "Saint Petersburg"
    address_repo.update(addr)
    assert address_repo.get_by_id(addr.address_id).city == "Saint Petersburg"


def test_address_delete(address_repo):
    addr = address_repo.add(Address(country="USA", city="NY", street="5th Ave", zip_code="10001"))
    assert address_repo.delete(addr.address_id) is True
    assert address_repo.get_by_id(addr.address_id) is None


def test_address_filter(address_repo):
    address_repo.add(Address(country="Russia", city="Moscow", street="Tverskaya", zip_code="101000"))
    address_repo.add(Address(country="Russia", city="Kazan", street="Baumana", zip_code="420000"))
    address_repo.add(Address(country="USA", city="Boston", street="Main St", zip_code="02101"))
    
    res = address_repo.find_filtered(country="Russia")
    assert len(res) == 2
    
    res_city = address_repo.find_filtered(city="Kazan")
    assert len(res_city) == 1


# ==================== TARIFF REPOSITORY ====================

@pytest.fixture(params=[ORMTariffRepository, SQLTariffRepository])
def tariff_repo(request):
    return request.param()


def test_tariff_add_and_get(tariff_repo):
    tariff = Tariff(
        tariff_name="Basic", description="Base plan",
        monthly_fee=500.0, included_minutes=300, is_active=True
    )
    added = tariff_repo.add(tariff)
    assert added.tariff_id is not None
    found = tariff_repo.get_by_id(added.tariff_id)
    assert found.tariff_name == "Basic"


def test_tariff_update(tariff_repo):
    tariff = tariff_repo.add(Tariff(
        tariff_name="Test", description="Desc",
        monthly_fee=100.0, included_minutes=100, is_active=True
    ))
    tariff.monthly_fee = 200.0
    tariff_repo.update(tariff)
    assert tariff_repo.get_by_id(tariff.tariff_id).monthly_fee == 200.0


def test_tariff_delete(tariff_repo):
    tariff = tariff_repo.add(Tariff(
        tariff_name="Del", description="To delete",
        monthly_fee=0.0, included_minutes=0, is_active=False
    ))
    assert tariff_repo.delete(tariff.tariff_id) is True
    assert tariff_repo.get_by_id(tariff.tariff_id) is None


def test_tariff_filter(tariff_repo):
    tariff_repo.add(Tariff(tariff_name="Premium", description="P", monthly_fee=1000, included_minutes=1000, is_active=True))
    tariff_repo.add(Tariff(tariff_name="Standard", description="S", monthly_fee=500, included_minutes=500, is_active=True))
    tariff_repo.add(Tariff(tariff_name="Old", description="O", monthly_fee=200, included_minutes=200, is_active=False))
    
    res = tariff_repo.find_filtered(tariff_name="Prem")
    assert len(res) == 1
    
    res_active = tariff_repo.find_filtered(is_active=True)
    assert len(res_active) == 2


# ==================== TARIFF RULE REPOSITORY ====================

@pytest.fixture(params=[ORMTariffRuleRepository, SQLTariffRuleRepository])
def tariff_rule_repo(request):
    return request.param()


@pytest.fixture
def sample_tariff(tariff_repo):
    return tariff_repo.add(Tariff(
        tariff_name="TestTariff", description="Test",
        monthly_fee=300, included_minutes=300, is_active=True
    ))


def test_tariff_rule_add_and_get(tariff_rule_repo, sample_tariff):
    rule = TariffRule(
        cost_per_min=2.5, currency="RUB",
        tariff_id=sample_tariff.tariff_id, rule_type="local"
    )
    added = tariff_rule_repo.add(rule)
    assert added.tariff_rule_id is not None
    found = tariff_rule_repo.get_by_id(added.tariff_rule_id)
    assert found.cost_per_min == 2.5


def test_tariff_rule_update(tariff_rule_repo, sample_tariff):
    rule = tariff_rule_repo.add(TariffRule(
        cost_per_min=1.0, currency="RUB",
        tariff_id=sample_tariff.tariff_id, rule_type="local"
    ))
    rule.cost_per_min = 3.0
    tariff_rule_repo.update(rule)
    assert tariff_rule_repo.get_by_id(rule.tariff_rule_id).cost_per_min == 3.0


def test_tariff_rule_delete(tariff_rule_repo, sample_tariff):
    rule = tariff_rule_repo.add(TariffRule(
        cost_per_min=5.0, currency="USD",
        tariff_id=sample_tariff.tariff_id, rule_type="international"
    ))
    assert tariff_rule_repo.delete(rule.tariff_rule_id) is True
    assert tariff_rule_repo.get_by_id(rule.tariff_rule_id) is None


def test_tariff_rule_find_by_tariff(tariff_rule_repo, sample_tariff):
    tariff_rule_repo.add(TariffRule(cost_per_min=1.0, currency="RUB", tariff_id=sample_tariff.tariff_id, rule_type="local"))
    tariff_rule_repo.add(TariffRule(cost_per_min=5.0, currency="RUB", tariff_id=sample_tariff.tariff_id, rule_type="intl"))
    
    rules = tariff_rule_repo.find_by_tariff(sample_tariff.tariff_id)
    assert len(rules) == 2


# ==================== CLIENT REPOSITORY ====================

@pytest.fixture(params=[ORMClientRepository, SQLClientRepository])
def client_repo(request):
    return request.param()


@pytest.fixture
def sample_address(address_repo):
    return address_repo.add(Address(country="Russia", city="Moscow", street="Main", zip_code="101000"))


def test_client_add_and_get(client_repo, sample_address):
    client = Client(
        full_name="Иванов И.И.", email="ivanov@mail.ru",
        created_at=datetime.now(), is_active=True,
        other_contact="+79001234567", address=sample_address.address_id
    )
    added = client_repo.add(client)
    assert added.client_id is not None
    found = client_repo.get_by_id(added.client_id)
    assert found.full_name == "Иванов И.И."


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
    client_repo.add(Client(full_name="Анна Смирнова", email="anna@mail.ru", created_at=datetime.now(), is_active=True, other_contact="", address=sample_address.address_id))
    client_repo.add(Client(full_name="Борис Петров", email="boris@mail.ru", created_at=datetime.now(), is_active=True, other_contact="", address=sample_address.address_id))
    client_repo.add(Client(full_name="Ольга Иванова", email="olga@mail.ru", created_at=datetime.now(), is_active=False, other_contact="", address=sample_address.address_id))
    
    res = client_repo.find_filtered(full_name="Анна")
    assert len(res) == 1
    
    res_active = client_repo.find_filtered(is_active=True)
    assert len(res_active) == 2


# ==================== PHONE NUMBER REPOSITORY ====================

@pytest.fixture(params=[ORMPhoneNumberRepository, SQLPhoneNumberRepository])
def phone_repo(request):
    return request.param()


@pytest.fixture
def sample_client(client_repo, sample_address):
    return client_repo.add(Client(
        full_name="Test Client", email="test@mail.ru",
        created_at=datetime.now(), is_active=True,
        other_contact="", address=sample_address.address_id
    ))


@pytest.fixture
def sample_tariff_rule(tariff_rule_repo, sample_tariff):
    return tariff_rule_repo.add(TariffRule(
        cost_per_min=2.0, currency="RUB",
        tariff_id=sample_tariff.tariff_id, rule_type="local"
    ))


def test_phone_add_and_get(phone_repo, sample_client, sample_tariff_rule):
    phone = PhoneNumber(
        client_id=sample_client.client_id,
        tariff_rule_id=sample_tariff_rule.tariff_rule_id,
        phone_number="+79001234567", status="active",
        created_at=datetime.now()
    )
    added = phone_repo.add(phone)
    assert added.number_id is not None
    found = phone_repo.get_by_id(added.number_id)
    assert found.phone_number == "+79001234567"


def test_phone_update(phone_repo, sample_client, sample_tariff_rule):
    phone = phone_repo.add(PhoneNumber(
        client_id=sample_client.client_id,
        tariff_rule_id=sample_tariff_rule.tariff_rule_id,
        phone_number="+79001111111", status="active",
        created_at=datetime.now()
    ))
    phone.status = "blocked"
    phone_repo.update(phone)
    assert phone_repo.get_by_id(phone.number_id).status == "blocked"


def test_phone_delete(phone_repo, sample_client, sample_tariff_rule):
    phone = phone_repo.add(PhoneNumber(
        client_id=sample_client.client_id,
        tariff_rule_id=sample_tariff_rule.tariff_rule_id,
        phone_number="+79009999999", status="active",
        created_at=datetime.now()
    ))
    assert phone_repo.delete(phone.number_id) is True
    assert phone_repo.get_by_id(phone.number_id) is None


def test_phone_find_by_client(phone_repo, sample_client, sample_tariff_rule):
    phone_repo.add(PhoneNumber(client_id=sample_client.client_id, tariff_rule_id=sample_tariff_rule.tariff_rule_id, phone_number="+79001111111", status="active", created_at=datetime.now()))
    phone_repo.add(PhoneNumber(client_id=sample_client.client_id, tariff_rule_id=sample_tariff_rule.tariff_rule_id, phone_number="+79002222222", status="active", created_at=datetime.now()))
    
    phones = phone_repo.find_by_client(sample_client.client_id)
    assert len(phones) == 2


def test_phone_find_by_number(phone_repo, sample_client, sample_tariff_rule):
    phone_repo.add(PhoneNumber(client_id=sample_client.client_id, tariff_rule_id=sample_tariff_rule.tariff_rule_id, phone_number="+79001234567", status="active", created_at=datetime.now()))
    
    found = phone_repo.find_by_number("+79001234567")
    assert found is not None
    assert found.phone_number == "+79001234567"


# ==================== CALL REPOSITORY ====================

@pytest.fixture(params=[ORMCallRepository, SQLCallRepository])
def call_repo(request):
    return request.param()


@pytest.fixture
def sample_phone(phone_repo, sample_client, sample_tariff_rule):
    return phone_repo.add(PhoneNumber(
        client_id=sample_client.client_id,
        tariff_rule_id=sample_tariff_rule.tariff_rule_id,
        phone_number="+79001234567", status="active",
        created_at=datetime.now()
    ))


def test_call_add_and_get(call_repo, sample_phone):
    call = Call(
        caller_number_id=sample_phone.number_id,
        callee_number_id=sample_phone.number_id,
        caller_external_number="+79001234567",
        callee_external_number="+79009876543",
        start_time=datetime(2024, 1, 1, 10, 0, 0),
        end_time=datetime(2024, 1, 1, 10, 5, 0),
        call_status="completed"
    )
    added = call_repo.add(call)
    assert added.call_id is not None
    found = call_repo.get_by_id(added.call_id)
    assert found.call_status == "completed"


def test_call_update(call_repo, sample_phone):
    call = call_repo.add(Call(
        caller_number_id=sample_phone.number_id,
        callee_number_id=sample_phone.number_id,
        caller_external_number="+79001111111",
        callee_external_number="+79002222222",
        start_time=datetime(2024, 1, 1, 12, 0, 0),
        end_time=datetime(2024, 1, 1, 12, 10, 0),
        call_status="completed"
    ))
    call.call_status = "missed"
    call_repo.update(call)
    assert call_repo.get_by_id(call.call_id).call_status == "missed"


def test_call_delete(call_repo, sample_phone):
    call = call_repo.add(Call(
        caller_number_id=sample_phone.number_id,
        callee_number_id=sample_phone.number_id,
        caller_external_number="+79003333333",
        callee_external_number="+79004444444",
        start_time=datetime(2024, 1, 1, 14, 0, 0),
        end_time=datetime(2024, 1, 1, 14, 2, 0),
        call_status="completed"
    ))
    assert call_repo.delete(call.call_id) is True
    assert call_repo.get_by_id(call.call_id) is None


def test_call_find_by_caller(call_repo, sample_phone):
    call_repo.add(Call(caller_number_id=sample_phone.number_id, callee_number_id=sample_phone.number_id, caller_external_number="+79001234567", callee_external_number="+79009999999", start_time=datetime(2024, 1, 1, 9, 0, 0), end_time=datetime(2024, 1, 1, 9, 5, 0), call_status="completed"))
    call_repo.add(Call(caller_number_id=sample_phone.number_id, callee_number_id=sample_phone.number_id, caller_external_number="+79001234567", callee_external_number="+79008888888", start_time=datetime(2024, 1, 1, 10, 0, 0), end_time=datetime(2024, 1, 1, 10, 3, 0), call_status="completed"))
    
    calls = call_repo.find_by_caller(sample_phone.number_id)
    assert len(calls) == 2


def test_call_find_by_date_range(call_repo, sample_phone):
    call_repo.add(Call(caller_number_id=sample_phone.number_id, callee_number_id=sample_phone.number_id, caller_external_number="+79001111111", callee_external_number="+79002222222", start_time=datetime(2024, 1, 15, 10, 0, 0), end_time=datetime(2024, 1, 15, 10, 5, 0), call_status="completed"))
    call_repo.add(Call(caller_number_id=sample_phone.number_id, callee_number_id=sample_phone.number_id, caller_external_number="+79003333333", callee_external_number="+79004444444", start_time=datetime(2024, 2, 20, 14, 0, 0), end_time=datetime(2024, 2, 20, 14, 10, 0), call_status="completed"))
    
    calls = call_repo.find_by_date_range(
        datetime(2024, 1, 1, 0, 0, 0),
        datetime(2024, 1, 31, 23, 59, 59)
    )
    assert len(calls) == 1


# ==================== TRANSACTION REPOSITORY ====================

@pytest.fixture(params=[ORMTransactionRepository, SQLTransactionRepository])
def transaction_repo(request):
    return request.param()


def test_transaction_add_and_get(transaction_repo, sample_phone):
    trans = Transaction(
        phone_number_id=sample_phone.number_id,
        amount=150.50, transaction_type="charge",
        description="Call charge", created_at=datetime.now()
    )
    added = transaction_repo.add(trans)
    assert added.transaction_id is not None
    found = transaction_repo.get_by_id(added.transaction_id)
    assert found.amount == 150.50


def test_transaction_update(transaction_repo, sample_phone):
    trans = transaction_repo.add(Transaction(
        phone_number_id=sample_phone.number_id,
        amount=100.0, transaction_type="charge",
        description="Test", created_at=datetime.now()
    ))
    trans.amount = 200.0
    transaction_repo.update(trans)
    assert transaction_repo.get_by_id(trans.transaction_id).amount == 200.0


def test_transaction_delete(transaction_repo, sample_phone):
    trans = transaction_repo.add(Transaction(
        phone_number_id=sample_phone.number_id,
        amount=50.0, transaction_type="payment",
        description="Payment", created_at=datetime.now()
    ))
    assert transaction_repo.delete(trans.transaction_id) is True
    assert transaction_repo.get_by_id(trans.transaction_id) is None


def test_transaction_find_by_phone(transaction_repo, sample_phone):
    transaction_repo.add(Transaction(phone_number_id=sample_phone.number_id, amount=100.0, transaction_type="charge", description="Charge 1", created_at=datetime.now()))
    transaction_repo.add(Transaction(phone_number_id=sample_phone.number_id, amount=200.0, transaction_type="charge", description="Charge 2", created_at=datetime.now()))
    
    trans = transaction_repo.find_by_phone_number(sample_phone.number_id)
    assert len(trans) == 2


def test_transaction_find_by_type(transaction_repo, sample_phone):
    transaction_repo.add(Transaction(phone_number_id=sample_phone.number_id, amount=100.0, transaction_type="charge", description="Charge", created_at=datetime.now()))
    transaction_repo.add(Transaction(phone_number_id=sample_phone.number_id, amount=500.0, transaction_type="payment", description="Payment", created_at=datetime.now()))
    transaction_repo.add(Transaction(phone_number_id=sample_phone.number_id, amount=50.0, transaction_type="refund", description="Refund", created_at=datetime.now()))
    
    charges = transaction_repo.find_by_type("charge")
    assert len(charges) == 1
    
    payments = transaction_repo.find_by_type("payment")
    assert len(payments) == 1
