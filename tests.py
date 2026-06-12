import secrets

import pytest

import transactions
import utils
from server import main, app as main_app

test_user_dict  = {'email': 'system@example.com', 'password': '1111'}

test_admin_dict  = {'email': 'admin@example.com', 'password': '123456', 'is_admin': True}


@pytest.fixture
def app():
    return main_app


async def async_login(app, js):
    request, response = await app.asgi_client.post('/login', json=js)

    # Assertions
    assert response.status == 200
    assert len(response.text) > 150

    print(response.text, len(response.text))

    return response.text


async def async_login_failed(app):
    request, response = await app.asgi_client.post('/login', json={'email': 'test@test.com'})

    assert response.status == 401
    assert response.json


async def async_get_users_data(app, token = None):
    request, response = await app.asgi_client.get('/user', headers={"Authorization": f"Bearer {token}"})

    assert response.status == 200
    assert type(response.json) == dict
    assert type(response.text) == str


async def async_get_users_data_failed(app):
    request, response = await app.asgi_client.get('/user')

    assert response.status == 401
    assert type(response.json) == dict
    assert type(response.text) == str



async def async_get_users_account_data(app, token = None):
    request, response = await app.asgi_client.get('/user/account', headers={"Authorization": f"Bearer {token}"})

    assert response.status == 200
    assert type(response.json) == dict
    print(response.json)
    assert response.json.get("accounts")


async def async_get_users_account_data_failed(app):
    request, response = await app.asgi_client.get('/user/account')

    assert response.status == 401
    assert type(response.json) == dict
    assert type(response.text) == str




async def async_get_users_transactions_data(app, token = None):
    request, response = await app.asgi_client.get('/user/transaction_list', headers={"Authorization": f"Bearer {token}"})

    assert response.status == 200
    assert type(response.json) == dict
    print(response.json)
    assert response.json.get("accounts")


async def async_get_users_transactions_data_failed(app):
    request, response = await app.asgi_client.get('/user/transaction_list')

    assert response.status == 401
    assert type(response.json) == dict
    assert type(response.text) == str







async def async_get_admin_data(app, token = None):
    request, response = await app.asgi_client.get('/admin', headers={"Authorization": f"Bearer {token}"})

    assert response.status == 200
    assert type(response.json) == dict
    assert type(response.text) == str


async def async_get_admin_data_failed(app):
    request, response = await app.asgi_client.get('/admin')

    assert response.status == 401
    assert type(response.json) == dict
    assert type(response.text) == str


async def async_create_user(app, token = None, user_data = None):
    request, response = await app.asgi_client.post('/admin/user', headers={"Authorization": f"Bearer {token}"}, json=user_data)
    print(response.text)

    assert response.status == 200
    assert type(response.json) == dict
    assert type(response.text) == str

    return response.json


async def async_update_user(app, token = None, user_data = None):
    request, response = await app.asgi_client.patch('/admin/user', headers={"Authorization": f"Bearer {token}"}, json=user_data)
    print(response.text)

    assert response.status == 200
    assert type(response.json) == dict
    assert type(response.text) == str



async def async_delete_user(app, token = None, uid = 0):
    request, response = await app.asgi_client.delete(f'/admin/user/{str(uid)}/', headers={"Authorization": f"Bearer {token}"})
    print(response.text)

    assert response.status == 200
    assert type(response.json) == dict
    assert type(response.text) == str


async def async_admin_get_all_users(app, token = None):
    request, response = await app.asgi_client.get(f'/admin/user', headers={"Authorization": f"Bearer {token}"})
    print(response.text)

    assert response.status == 200
    assert type(response.json) == dict
    assert type(response.text) == str


async def transactions_web_hook(app, token):
    transaction_data = {
        "transaction_id": secrets.token_urlsafe(27),
        "user_id": 5,
        "account_id": 3,
        "amount": 100,
        "signature": ""
    }
    transaction_data['signature'] = utils.get_hash(transaction_data, transactions.get_secret_key())

    request, response = await app.asgi_client.post(f'/transaction', headers={"Authorization": f"Bearer {token}"},
                                                   json=transaction_data)
    print(response.text)

    assert response.status == 200
    assert type(response.json) == dict
    assert type(response.text) == str


@pytest.mark.asyncio
async def test_async_endpoints(app):
    token = await async_login(app, test_user_dict)
    await async_login_failed(app)

    await async_get_users_data(app, token)
    await async_get_users_data_failed(app)

    await async_get_users_account_data(app, token)
    await async_get_users_account_data_failed(app)

    await async_get_users_transactions_data(app, token)
    await async_get_users_transactions_data_failed(app)

    # for admin
    token = await async_login(app, test_admin_dict)

    await async_get_admin_data(app, token)
    await async_get_admin_data_failed(app)

    new_user = await async_create_user(app, token, {"email": "11111111", "password": "22222222", "full_name": "33333333"})
    res = await async_update_user(app, token, {"email": "22222222", "password": "33333333", "id": new_user["user"]["id"]})
    res = await async_delete_user(app, token, new_user["user"]["id"])

    await async_admin_get_all_users(app, token)







