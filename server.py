import os
import sys

from sanic import Sanic, Request, json
from sanic.exceptions import Unauthorized
import jwt

app = Sanic("TransactionApp")

from config import Settings

app.config.SECRET = os.environ.get("APP_SECRET", os.getenv("APP_SECRET"))

from login import login_bp
from user_endpoints import user_bp
from admin_endpoints import admin_bp
from transactions import transactions_bp

app.blueprint(login_bp)
app.blueprint(user_bp)
app.blueprint(admin_bp)
app.blueprint(transactions_bp)


from database import DatabaseConfig

from contextvars import ContextVar

_base_model_session_ctx = ContextVar("session")


@app.before_server_start
async def setup_dependencies(app: Sanic):
    app.ctx.settings, app.ctx.is_docker = get_db_settings()
    app.ctx.database_config = DatabaseConfig(app.ctx.settings.get_db_url())


@app.get("/health")
async def health_check(request):
    return json({"status": "healthy"}, status=200)



@app.middleware("request")
async def inject_session(request):
    request.ctx.session = app.ctx.database_config.async_session_maker()
    request.ctx.session_ctx_token = _base_model_session_ctx.set(request.ctx.session)


@app.middleware("response")
async def close_session(request, response):
    if hasattr(request.ctx, "session_ctx_token"):
        _base_model_session_ctx.reset(request.ctx.session_ctx_token)
        await request.ctx.session.close()


@app.on_request
async def authenticate(request: Request):
    # Exclude public login/register routes
    if request.path in ["/login", "/register", "/health"]:
        return

    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise Unauthorized("Missing or invalid token.")

    token = auth_header.split(" ")[1]
    try:
        payload = jwt.decode(token, app.config.SECRET, algorithms=["HS256"])
        request.ctx.user = payload
    except jwt.PyJWTError:
        raise Unauthorized("Invalid or expired token.")



def get_db_settings(from_docker=False):

    args = sys.argv[1:]

    is_docker = False if len(args) < 1 else True
    if is_docker:
        p1 = args[0]
    else:
        p1 = None

    if is_docker and p1 == "docker":
        docker_db_config = {
            "DB_USER": os.environ.get("POSTGRES_USER", "postgres"),
            "DB_PASSWORD": os.environ.get("POSTGRES_PASSWORD", "postgres"),
            "DB_HOST": os.environ.get("POSTGRES_HOST", "localhost"),
            "DB_PORT": 5432,
            "DB_NAME": os.environ.get("POSTGRES_DB", "postgres"),
        }
        return Settings(**docker_db_config), is_docker
    else:
        docker_db_config = {
            "DB_USER": os.environ.get("POSTGRES_USER", "postgres"),
            "DB_PASSWORD": os.environ.get("POSTGRES_PASSWORD", "postgres"),
            "DB_HOST": os.environ.get("POSTGRES_HOST", "localhost"),
            "DB_PORT": 5432,
            "DB_NAME": os.environ.get("POSTGRES_DB", "postgres"),
        }
        return Settings(**docker_db_config), is_docker


def main(app: Sanic = app):
    app.run(host="0.0.0.0", port=8000, fast=True, auto_reload=False)



if __name__ == "__main__":
    # global app
    main(app)
