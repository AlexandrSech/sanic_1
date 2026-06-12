
FROM sanicframework/sanic:3.11-latest
ENV RUNNING_IN_DOCKER=true

WORKDIR /sanic

COPY . .

RUN pip install -r requirements.txt

EXPOSE 8000

RUN chmod +x /sanic/entrypoint.sh




