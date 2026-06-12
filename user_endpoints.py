"""
Пользователь должен иметь следующие возможности:
Авторизоваться по email/password
Получить данные о себе(id, email, full_name)
Получить список своих счетов и балансов
Получить список своих платежей
"""


from sanic import Blueprint, text, json

from models import User, Account
from sqlalchemy import select

user_bp = Blueprint("user", url_prefix="/user")


async def users_input(request):
    async with request.ctx.session as session:
        uid = request.ctx.user.get("id")
        if not uid:
            return json({"Error": "Not authenticated!"}, status=401)
        stmt = select(User).where(User.id == uid)
        result = await session.execute(stmt)
        user = result.unique().scalar_one_or_none()
        if result.raw.rowcount == 0:
            return json({"Error": "User not found"}, 404)
        return user

@user_bp.get("/")
async def get_users_data(request):
    user_io =  await users_input(request)
    if hasattr(user_io, "status_code"):
        return user_io
    user = user_io

    user_dict = user.to_user_dict()
    print(user_dict)
    return json(user_dict)


@user_bp.get("/account")
async def get_users_account_data(request):
    user_io = await users_input(request)
    if hasattr(user_io, "status_code"):
        return user_io
    user = user_io

    user_dict = user.to_dict()
    return json({"accounts": user_dict.get("accounts")})

@user_bp.get("/transaction_list")
async def get_users_transactions_data(request):
    user_io = await users_input(request)
    if hasattr(user_io, "status_code"):
        return user_io
    user = user_io

    uid = user.to_dict().get("id")

    async with request.ctx.session as session:
        q = select(Account).where(Account.user_id == uid)
        result = await session.execute(q)
        if result.raw.rowcount == 0:
            return json({"Error": "Accounts not found"}, 404)
        return json({"accounts": [acc.to_full_dict() for acc in result.unique().scalars()]})




