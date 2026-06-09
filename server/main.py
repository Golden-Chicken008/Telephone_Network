import uvicorn
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from server.database import engine, Base, get_db, SessionLocal
from server.models import (
    UserDB, Token,
    Address, AddressCreate, AddressUpdate,
    Tariff, TariffCreate, TariffUpdate,
    TariffRule, TariffRuleCreate, TariffRuleUpdate,
    Client, ClientCreate, ClientUpdate,
    PhoneNumber, PhoneNumberCreate, PhoneNumberUpdate,
    Call, CallCreate, CallUpdate,
    Transaction, TransactionCreate, TransactionUpdate
)
from server.repositories import RepositoryFactory, IRepository
from server.auth import get_password_hash, create_access_token, authenticate_user
from server.config import SECRET_KEY, ALGORITHM, USE_MODE
from datetime import datetime
from typing import Optional

app = FastAPI(title="Telephone Network API", version="1.0")
security = HTTPBearer()

# ==================== STARTUP & AUTH ====================

@app.on_event("startup")
def startup():
    # Создаем таблицы, если их нет
    Base.metadata.create_all(bind=engine)
    
    # Безопасно создаем админа, если его нет (используем контекстный менеджер для закрытия сессии)
    with SessionLocal() as db:
        if not db.query(UserDB).first():
            admin = UserDB(username="admin", hashed_password=get_password_hash("admin123"), role="admin")
            db.add(admin)
            db.commit()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

@app.post("/login")
def login(username: str, password: str):
    # Проверяем учетные данные пользователя
    user = authenticate_user(username, password)
    if not user:
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")
    
    # Создаем JWT-токен
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# ==================== DEPENDENCIES (FACTORY WRAPPERS) ====================
# Эти функции обеспечивают передачу активной сессии БД в Factory Method

def get_address_repo(session: Session = Depends(get_db)) -> IRepository[Address]:
    return RepositoryFactory.get_address_repository(session)

def get_tariff_repo(session: Session = Depends(get_db)) -> IRepository[Tariff]:
    return RepositoryFactory.get_tariff_repository(session)

def get_tariff_rule_repo(session: Session = Depends(get_db)) -> IRepository[TariffRule]:
    return RepositoryFactory.get_tariff_rule_repository(session)

def get_client_repo(session: Session = Depends(get_db)) -> IRepository[Client]:
    return RepositoryFactory.get_client_repository(session)

def get_phone_number_repo(session: Session = Depends(get_db)) -> IRepository[PhoneNumber]:
    return RepositoryFactory.get_phone_number_repository(session)

def get_call_repo(session: Session = Depends(get_db)) -> IRepository[Call]:
    return RepositoryFactory.get_call_repository(session)

def get_transaction_repo(session: Session = Depends(get_db)) -> IRepository[Transaction]:
    return RepositoryFactory.get_transaction_repository(session)


# ==================== ADDRESS ====================

@app.post("/addresses")
def create_address(
    address: AddressCreate,
    repo: IRepository[Address] = Depends(get_address_repo),
    _: str = Depends(get_current_user)
):
    db_obj = Address(**address.model_dump())
    return repo.add(db_obj)

@app.get("/addresses")
def list_addresses(
    country: Optional[str] = None,
    city: Optional[str] = None,
    repo: IRepository[Address] = Depends(get_address_repo),
    _: str = Depends(get_current_user)
):
    return repo.find_filtered(country, city) # type: ignore

@app.get("/addresses/{address_id}")
def get_address(
    address_id: int,
    repo: IRepository[Address] = Depends(get_address_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(address_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    return obj

@app.put("/addresses/{address_id}")
def update_address(
    address_id: int,
    address: AddressUpdate,
    repo: IRepository[Address] = Depends(get_address_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(address_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    for k, v in address.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return repo.update(obj)

@app.delete("/addresses/{address_id}")
def delete_address(
    address_id: int,
    repo: IRepository[Address] = Depends(get_address_repo),
    _: str = Depends(get_current_user)
):
    if not repo.delete(address_id):
        raise HTTPException(404, "Не найден")
    return {"status": "deleted"}


# ==================== TARIFFS ====================

@app.post("/tariffs")
def create_tariff(
    tariff: TariffCreate,
    repo: IRepository[Tariff] = Depends(get_tariff_repo),
    _: str = Depends(get_current_user)
):
    db_obj = Tariff(**tariff.model_dump())
    return repo.add(db_obj)

@app.get("/tariffs")
def list_tariffs(
    tariff_name: Optional[str] = None,
    is_active: Optional[bool] = None,
    repo: IRepository[Tariff] = Depends(get_tariff_repo),
    _: str = Depends(get_current_user)
):
    return repo.find_filtered(tariff_name, is_active) # type: ignore

@app.get("/tariffs/{tariff_id}")
def get_tariff(
    tariff_id: int,
    repo: IRepository[Tariff] = Depends(get_tariff_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(tariff_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    return obj

@app.put("/tariffs/{tariff_id}")
def update_tariff(
    tariff_id: int,
    tariff: TariffUpdate,
    repo: IRepository[Tariff] = Depends(get_tariff_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(tariff_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    for k, v in tariff.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return repo.update(obj)

@app.delete("/tariffs/{tariff_id}")
def delete_tariff(
    tariff_id: int,
    repo: IRepository[Tariff] = Depends(get_tariff_repo),
    _: str = Depends(get_current_user)
):
    if not repo.delete(tariff_id):
        raise HTTPException(404, "Не найден")
    return {"status": "deleted"}


# ==================== TARIFF RULES ====================

@app.post("/tariff-rules")
def create_tariff_rule(
    rule: TariffRuleCreate,
    repo: IRepository[TariffRule] = Depends(get_tariff_rule_repo),
    _: str = Depends(get_current_user)
):
    db_obj = TariffRule(**rule.model_dump())
    return repo.add(db_obj)

@app.get("/tariff-rules")
def list_tariff_rules(
    repo: IRepository[TariffRule] = Depends(get_tariff_rule_repo),
    _: str = Depends(get_current_user)
):
    return repo.get_all()

@app.get("/tariff-rules/{rule_id}")
def get_tariff_rule(
    rule_id: int,
    repo: IRepository[TariffRule] = Depends(get_tariff_rule_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(rule_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    return obj

@app.get("/tariffs/{tariff_id}/rules")
def get_rules_by_tariff(
    tariff_id: int,
    repo: IRepository[TariffRule] = Depends(get_tariff_rule_repo),
    _: str = Depends(get_current_user)
):
    return repo.find_by_tariff(tariff_id) # type: ignore

@app.put("/tariff-rules/{rule_id}")
def update_tariff_rule(
    rule_id: int,
    rule: TariffRuleUpdate,
    repo: IRepository[TariffRule] = Depends(get_tariff_rule_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(rule_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    for k, v in rule.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return repo.update(obj)

@app.delete("/tariff-rules/{rule_id}")
def delete_tariff_rule(
    rule_id: int,
    repo: IRepository[TariffRule] = Depends(get_tariff_rule_repo),
    _: str = Depends(get_current_user)
):
    if not repo.delete(rule_id):
        raise HTTPException(404, "Не найден")
    return {"status": "deleted"}


# ==================== CLIENTS ====================

@app.post("/clients")
def create_client(
    client: ClientCreate,
    repo: IRepository[Client] = Depends(get_client_repo),
    _: str = Depends(get_current_user)
):
    db_obj = Client(**client.model_dump())
    return repo.add(db_obj)

@app.get("/clients")
def list_clients(
    full_name: Optional[str] = None,
    email: Optional[str] = None,
    is_active: Optional[bool] = None,
    repo: IRepository[Client] = Depends(get_client_repo),
    _: str = Depends(get_current_user)
):
    return repo.find_filtered(full_name, email, is_active) # type: ignore

@app.get("/clients/{client_id}")
def get_client(
    client_id: int,
    repo: IRepository[Client] = Depends(get_client_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(client_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    return obj

@app.put("/clients/{client_id}")
def update_client(
    client_id: int,
    client: ClientUpdate,
    repo: IRepository[Client] = Depends(get_client_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(client_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    for k, v in client.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return repo.update(obj)

@app.delete("/clients/{client_id}")
def delete_client(
    client_id: int,
    repo: IRepository[Client] = Depends(get_client_repo),
    _: str = Depends(get_current_user)
):
    if not repo.delete(client_id):
        raise HTTPException(404, "Не найден")
    return {"status": "deleted"}


# ==================== PHONE NUMBERS ====================

@app.post("/phone-numbers")
def create_phone_number(
    phone: PhoneNumberCreate,
    repo: IRepository[PhoneNumber] = Depends(get_phone_number_repo),
    _: str = Depends(get_current_user)
):
    db_obj = PhoneNumber(**phone.model_dump())
    return repo.add(db_obj)

@app.get("/phone-numbers")
def list_phone_numbers(
    repo: IRepository[PhoneNumber] = Depends(get_phone_number_repo),
    _: str = Depends(get_current_user)
):
    return repo.get_all()

@app.get("/phone-numbers/{number_id}")
def get_phone_number(
    number_id: int,
    repo: IRepository[PhoneNumber] = Depends(get_phone_number_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(number_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    return obj

@app.get("/clients/{client_id}/phone-numbers")
def get_phones_by_client(
    client_id: int,
    repo: IRepository[PhoneNumber] = Depends(get_phone_number_repo),
    _: str = Depends(get_current_user)
):
    return repo.find_by_client(client_id) # type: ignore

@app.get("/phone-numbers/lookup/{phone_number}")
def find_phone_by_number(
    phone_number: str,
    repo: IRepository[PhoneNumber] = Depends(get_phone_number_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.find_by_number(phone_number) # type: ignore
    if not obj:
        raise HTTPException(404, "Не найден")
    return obj

@app.put("/phone-numbers/{number_id}")
def update_phone_number(
    number_id: int,
    phone: PhoneNumberUpdate,
    repo: IRepository[PhoneNumber] = Depends(get_phone_number_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(number_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    for k, v in phone.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return repo.update(obj)

@app.delete("/phone-numbers/{number_id}")
def delete_phone_number(
    number_id: int,
    repo: IRepository[PhoneNumber] = Depends(get_phone_number_repo),
    _: str = Depends(get_current_user)
):
    if not repo.delete(number_id):
        raise HTTPException(404, "Не найден")
    return {"status": "deleted"}


# ==================== CALLS ====================

@app.post("/calls")
def create_call(
    call: CallCreate,
    repo: IRepository[Call] = Depends(get_call_repo),
    _: str = Depends(get_current_user)
):
    db_obj = Call(**call.model_dump())
    return repo.add(db_obj)

@app.get("/calls")
def list_calls(
    repo: IRepository[Call] = Depends(get_call_repo),
    _: str = Depends(get_current_user)
):
    return repo.get_all()

@app.get("/calls/{call_id}")
def get_call(
    call_id: int,
    repo: IRepository[Call] = Depends(get_call_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(call_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    return obj

@app.get("/calls/caller/{caller_number_id}")
def get_calls_by_caller(
    caller_number_id: int,
    repo: IRepository[Call] = Depends(get_call_repo),
    _: str = Depends(get_current_user)
):
    return repo.find_by_caller(caller_number_id) # type: ignore

@app.get("/calls/callee/{callee_number_id}")
def get_calls_by_callee(
    callee_number_id: int,
    repo: IRepository[Call] = Depends(get_call_repo),
    _: str = Depends(get_current_user)
):
    return repo.find_by_callee(callee_number_id) # type: ignore

@app.get("/calls/range")
def get_calls_by_date_range(
    start_date: datetime,
    end_date: datetime,
    repo: IRepository[Call] = Depends(get_call_repo),
    _: str = Depends(get_current_user)
):
    return repo.find_by_date_range(start_date, end_date) # type: ignore

@app.put("/calls/{call_id}")
def update_call(
    call_id: int,
    call: CallUpdate,
    repo: IRepository[Call] = Depends(get_call_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(call_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    for k, v in call.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return repo.update(obj)

@app.delete("/calls/{call_id}")
def delete_call(
    call_id: int,
    repo: IRepository[Call] = Depends(get_call_repo),
    _: str = Depends(get_current_user)
):
    if not repo.delete(call_id):
        raise HTTPException(404, "Не найден")
    return {"status": "deleted"}


# ==================== TRANSACTIONS ====================

@app.post("/transactions")
def create_transaction(
    transaction: TransactionCreate,
    repo: IRepository[Transaction] = Depends(get_transaction_repo),
    _: str = Depends(get_current_user)
):
    db_obj = Transaction(**transaction.model_dump())
    return repo.add(db_obj)

@app.get("/transactions")
def list_transactions(
    repo: IRepository[Transaction] = Depends(get_transaction_repo),
    _: str = Depends(get_current_user)
):
    return repo.get_all()

@app.get("/transactions/{transaction_id}")
def get_transaction(
    transaction_id: int,
    repo: IRepository[Transaction] = Depends(get_transaction_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(transaction_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    return obj

@app.get("/phone-numbers/{phone_number_id}/transactions")
def get_transactions_by_phone(
    phone_number_id: int,
    repo: IRepository[Transaction] = Depends(get_transaction_repo),
    _: str = Depends(get_current_user)
):
    return repo.find_by_phone_number(phone_number_id) # type: ignore

@app.get("/calls/{call_id}/transactions")
def get_transactions_by_call(
    call_id: int,
    repo: IRepository[Transaction] = Depends(get_transaction_repo),
    _: str = Depends(get_current_user)
):
    return repo.find_by_call(call_id) # type: ignore

@app.get("/transactions/type/{transaction_type}")
def get_transactions_by_type(
    transaction_type: str,
    repo: IRepository[Transaction] = Depends(get_transaction_repo),
    _: str = Depends(get_current_user)
):
    return repo.find_by_type(transaction_type) # type: ignore

@app.put("/transactions/{transaction_id}")
def update_transaction(
    transaction_id: int,
    transaction: TransactionUpdate,
    repo: IRepository[Transaction] = Depends(get_transaction_repo),
    _: str = Depends(get_current_user)
):
    obj = repo.get_by_id(transaction_id)
    if not obj:
        raise HTTPException(404, "Не найден")
    for k, v in transaction.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    return repo.update(obj)

@app.delete("/transactions/{transaction_id}")
def delete_transaction(
    transaction_id: int,
    repo: IRepository[Transaction] = Depends(get_transaction_repo),
    _: str = Depends(get_current_user)
):
    if not repo.delete(transaction_id):
        raise HTTPException(404, "Не найден")
    return {"status": "deleted"}


if __name__ == "__main__":
    print(f"Запуск сервера. Режим БД: {USE_MODE.value}")
    uvicorn.run("server.main:app", host="127.0.0.1", port=8000, reload=True)
