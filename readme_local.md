# step 1: set up venv and install dependencies
pip install -r requirements.txt

# step 2: set up db connection in .env

# step 3: do migration
alembic upgrade head

# step 4: run tests
uv run pytest tests.py

# or run server
uv run python server.py