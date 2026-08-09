FROM python:3.12-slim

WORKDIR /app

# Copie et installation des dépendances d'abord (mise en cache Docker :
# ce layer n'est reconstruit que si requirements.txt change)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code applicatif
COPY app ./app

EXPOSE 5000

CMD ["flask", "--app", "app", "run", "--host=0.0.0.0", "--port=5000"]
