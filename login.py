import jwt
from sanic import Blueprint, text, json

from models import User
from sqlalchemy import select

# from server import protected_endpoint

login_bp = Blueprint("login", url_prefix="/login")

@login_bp.post("/")
async def do_login(request):
    email = request.json.get("email", None)
    password = request.json.get("password", None)
    is_admin = request.json.get("is_admin", False)
    async with request.ctx.session as session:
        stmt = select(User).where(User.email == email)
        result = await session.execute(stmt)
        if result.raw.rowcount == 0:
            return json({"Error": "There is no user with that email or password"},  401)
        user = result.unique().scalar_one_or_none()
        user_dict = user.to_user_dict()
        if not user.check_password(password):
            return json({"Error": "Password do not match"}, 401)

        if not user.check_is_admin(is_admin):
            return json({"Error": "Its not admin"}, 401)
        if is_admin:
            user_dict = user.to_admin_dict()
    token = jwt.encode(user_dict, request.app.config.SECRET)
    return text(token)

