## Тесты API Яндекс.Диска — создание папки

- **Зависимости**: `requests`, `python-dotenv`.
- **Токен**: укажите OAuth-токен в `.env` (файл `.env` должен быть создан вручную) или экспортируйте переменную окружения.

### Запуск реальных интеграционных тестов
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# Вариант 1: создать файл .env со строкой YANDEX_TOKEN=...
# Вариант 2: экспортировать переменную окружения
export YANDEX_TOKEN=ваш_токен
python -m unittest discover -v tests
```

### Запуск мок-тестов (без реальных токенов и сети)
```bash
source .venv/bin/activate
python -m unittest -v tests/test_yandex_disk_mock.py
```

### Что проверяем
- **201 Created** при создании папки.
- **Папка появляется** в ресурсе (`GET /v1/disk/resources`).
- **409 Conflict** при повторном создании той же папки.
- **400 Bad Request** для недопустимого имени (например, с `/`).
