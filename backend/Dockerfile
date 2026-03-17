    # Используем легкий образ Python
    FROM python:3.11-slim

    # Устанавливаем рабочую директорию
    WORKDIR /app

    # Копируем требования и устанавливаем их
    COPY requirements.txt .
    RUN pip install --no-cache-dir -r requirements.txt

    # Копируем весь код приложения
    COPY . .

    # Открываем порт, на котором работает FastAPI
    EXPOSE 8000

    # Команда запуска сервера
    # Замените 'main' на имя вашего файла (например, main.py), если оно другое
    CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]