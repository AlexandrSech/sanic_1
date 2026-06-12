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

    assert response.status == 200
    assert len(response.text) > 150

    print(response.text, len(response.text))

    return response.text

async def transactions_web_hook(app, token):
    transaction_data = {
        "transaction_id": secrets.token_urlsafe(27),
        "user_id": 2,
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
async def test_async_transactions(app):
    token = await async_login(app, test_user_dict)

    await transactions_web_hook(app, token)
