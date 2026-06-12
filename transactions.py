"""

Для работы с платежами должен быть реализован роут эмулирующий обработку вебхука от сторонней платежной системы.
Структура json-объекта для обработки вебхука должна состоять из следующих полей:
transaction_id - уникальный идентификатор транзакции в “сторонней системе”
account_id - уникальный идентификатор счета пользователя
user_id - уникальный идентификатор счета пользователя
amount - сумма пополнения счета пользователя
signature - подпись объекта

signature должна формироваться через SHA256 хеш, для строки состоящей из конкатенации значений объекта в алфавитном порядке ключей и “секретного ключа” хранящегося в конфигурации проекта ({account_id}{amount}{transaction_id}{user_id}{secret_key}).

Пример, для secret_key gfdmhghif38yrf9ew0jkf32:
# {
#   "transaction_id": "5eae174f-7cd0-472c-bd36-35660f00132b",
#   "user_id": 1,
#   "account_id": 1,
#   "amount": 100,
#   "signature": "7b47e41efe564a062029da3367bde8844bea0fb049f894687cee5d57f2858bc8"
# }

При обработке вебхука необходимо:
# Проверить подпись объекта
# Проверить существует ли у пользователя такой счет - если нет, его необходимо создать
# Сохранить транзакцию в базе данных
# Начислить сумму транзакции на счет пользователя

Транзакции являются уникальными, начисление суммы с одним transaction_id должно производиться только один раз.

"""
import secrets

import jwt
from sanic import Blueprint, text, json
from sanic.views import HTTPMethodView

from models import User, Account, Transaction
from sqlalchemy import select, delete

from utils import get_hash

transactions_bp = Blueprint("transaction", url_prefix="/transaction")



def get_secret_key():
    secret_key = secrets.token_urlsafe(32)
    # secret_key = "6_Ui7kLQmcYZqGp-IwMD_klkBTAWsGiynEbidsrz7fM"
    return secret_key



@transactions_bp.post("/")
async def new_transaction(request):

    transaction_data = {
        "transaction_id": request.json.get("transaction_id", None),
        "user_id": request.json.get("user_id", None),
        "account_id": request.json.get("account_id", None),
        "amount": request.json.get("amount", None),
        "signature": request.json.get("signature", False)
    }
    transaction_data = {key: value for key, value in transaction_data.items() if value}

    if list(transaction_data.keys()) != ["transaction_id", "user_id", "account_id", "amount", "signature"]:
        return json({"Error": "Invalid transaction data."}, 401)

    secret_key = get_secret_key()
    # Проверить подпись объекта
    signature = get_hash(transaction_data, secret_key)

    if signature != transaction_data["signature"]:
        return json({"Error": "Invalid signature."}, 401)

    # Проверить существует ли у пользователя такой счет - если нет, его необходимо создать
    async with request.ctx.session as session:
        try:
            user = await User().get_by_id(transaction_data.get("user_id"), session)
            if not user:
                return json({"Error": "User does not exist."}, 401)

            if transaction_data['account_id'] not in [acc.id for acc in user.accounts]:
                async with session.begin():
                    new_acc = Account(user=user, user_id=user.id)
                    session.add(new_acc)
                    session.commit()
                acc_id = new_acc.id
            else:
                acc_id = transaction_data['account_id']

            # Сохранить транзакцию в базе данных
            async with session.begin():
                new_tr = Transaction(
                    amount=transaction_data['amount'],
                    transaction_id=transaction_data['transaction_id'],
                    account_id=transaction_data['account_id'],
                )
                session.add(new_tr)
                session.commit()

                # Начислить сумму транзакции на счет пользователя
                stmt = select(Account).where(Account.id == acc_id)
                result = await session.execute(stmt)
                account = result.unique().scalar_one_or_none()
                account.balance += transaction_data['amount']
                session.commit()
        except Exception as e:
            session.rollback()
            return json({"Error": str(e)}, 401)

    return json({"result": "success"}, 200)
