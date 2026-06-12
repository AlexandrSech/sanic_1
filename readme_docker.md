# step 1: set up db connection in .env

# step 2: build
docker build . -t my-sanic-image
docker compose build --no-cache

# step 3: do migration
docker compose run mysanic alembic upgrade head

# step 4: run tests
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit --exit-code-from mysanic_test

# or run server
docker compose up --build --force-recreate