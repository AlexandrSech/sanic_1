"""
Администратор должен иметь следующие возможности:
    Авторизоваться по email/password
    Получить данные о себе (id, email, full_name)
    Создать/Удалить/Обновить пользователя
    Получить список пользователей и список его счетов с балансами
"""


from sanic import Blueprint, text, json
from sanic.views import HTTPMethodView

from models import User, Account
from sqlalchemy import select, delete

admin_bp = Blueprint("admin", url_prefix="/admin")



async def admins_input(request):
    async with request.ctx.session as session:
        uid = request.ctx.user.get("id")
        if not uid:
            return json({"Error": "Not authenticated!"}, status=401), False
        stmt = select(User).where(User.id == uid)
        result = await session.execute(stmt)
        user = result.unique().scalar_one_or_none()
        if result.raw.rowcount == 0:
            return json({"Error": "User not found"}, 404), False

        if not user.check_is_admin(True):
            return json({"Error": "Its not admin"}, 401), False

        return user, True



@admin_bp.get("/")
async def get_admins_data(request):
    user_io, is_auth = await admins_input(request)
    if not is_auth:
        return user_io
    user = user_io

    user_dict = user.to_admin_dict()
    return json(user_dict)



class UserCRUDView(HTTPMethodView):

    async def get(self, request):
        admin_io, is_auth = await admins_input(request)
        if not is_auth:
            return admin_io

        async with request.ctx.session as session:
            stmt = select(User)
            result = await session.execute(stmt)
            # users = result.unique().scalar_one_or_none()
            users = result.scalars().unique().all()
            users = {"users": [u.to_full_dict() for u in users]}

        return json(users, 200)



    async def post(self, request):
        admin_io, is_auth = await admins_input(request)
        if not is_auth:
            return admin_io

        user_data = {
            "id": request.json.get("id", None),
            "full_name": request.json.get("full_name", None),
            "email": request.json.get("email", None),
            "password": request.json.get("password", None),
            "is_admin": request.json.get("is_admin", False)
        }
        user_data = {key: value for key, value in user_data.items() if value}

        async with request.ctx.session as session:
            async with session.begin():
                new_user = User(**user_data)
                session.add(new_user)
                session.commit()
        if new_user:
            return json({"user": new_user.to_user_dict()})
        return json({"error": "unknown error in admin_user_route"}, 500)

    async def patch(self, request):
        admin_io, is_auth = await admins_input(request)
        if not is_auth:
            return admin_io

        user_data = {
            "id": request.json.get("id", None),
            "full_name": request.json.get("full_name", None),
            "email": request.json.get("email", None),
            "password": request.json.get("password", None),
            "is_admin": request.json.get("is_admin", False)
        }
        user_data = {key: value for key, value in user_data.items() if value}

        if user_data:
            if user_data.get("id"):
                async with request.ctx.session as session:
                    async with session.begin():
                        try:
                            # user_to_update = session.get(User, user_data.get("id"))
                            user_id = int(user_data.get("id"))
                            stmt = select(User).where(User.id == user_id)
                            result = await session.execute(stmt)
                            user_to_update = result.unique().scalar_one_or_none()

                            if not user_to_update:
                                return json({"Error": "User not found"}, 404)

                            for key, value in user_data.items():
                                if hasattr(user_to_update, key):
                                    setattr(user_to_update, key, value)

                            session.commit()
                            return json({"user": user_data.get("id")}, 200)
                        except Exception as e:
                            session.rollback()
                            return json({"Error": str(e)}, 500)
        return json({"error": "unknown error in admin_user_route"}, 500)

    async def delete(self, request, user_id: int):
        admin_io, is_auth = await admins_input(request)
        if not is_auth:
            return admin_io

        if user_id:
            async with request.ctx.session as session:
                async with session.begin():
                    try:
                        user_id = int(user_id)
                        stmt = select(User).where(User.id == user_id)
                        result = await session.execute(stmt)
                        user_to_delete = result.unique().scalar_one_or_none()

                        if not user_to_delete:
                            return json({"Error": "User not found"}, 404)
                        rd = await session.delete(user_to_delete)
                        session.commit()


                    except Exception as e:
                        session.rollback()
                        return json({"Error": str(e)}, 500)
        return json({"result": "success"}, 200)

        return json({"error": "unknown error in admin_user_route_delete"}, 500)

admin_bp.add_route(UserCRUDView.as_view(), "/user", name="admin_user_create_update")
admin_bp.add_route(UserCRUDView.as_view(), "/user/<user_id>", name="admin_user_delete")
