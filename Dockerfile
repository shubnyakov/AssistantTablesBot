FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Создаём пользователя с UID 1000 (совпадает с обычным пользователем в Ubuntu/macOS)
# Создаём папку data и отдаём её этому пользователю
RUN useradd --uid 1000 --create-home botuser \
    && mkdir -p /app/data \
    && chown botuser:botuser /app/data

USER botuser

CMD ["python", "main.py"]