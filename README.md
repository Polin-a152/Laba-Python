# Вариант 1. «Последняя коробка»

Python 3.12, FastAPI. Из корня репозитория:

```sh
python -m pip install -r requirements-dev.txt
python -m uvicorn app:app
```

Swagger: http://127.0.0.1:8000/docs. Начальные данные: examples/config.json; альтернативный путь задаётся переменной APP_CONFIG.

## Контрольный сценарий

На новом сервере последовательно выполнить (в Windows можно использовать curl.exe или Swagger):

```sh
curl http://127.0.0.1:8000/state
curl -i -X POST http://127.0.0.1:8000/reservations -H 'Content-Type: application/json' -d '{"id":"r1","sku":"A","quantity":5}'
curl -i -X POST http://127.0.0.1:8000/reservations -H 'Content-Type: application/json' -d '{"id":"r2","sku":"A","quantity":1}'
curl -i -X DELETE http://127.0.0.1:8000/reservations/r1
curl -i -X POST http://127.0.0.1:8000/reservations -H 'Content-Type: application/json' -d '{"id":"r2","sku":"A","quantity":1}'
curl http://127.0.0.1:8000/state
```

Ответы по порядку:

1. 200 `{"available":{"A":5},"active_ids":[]}`
2. 201 `{"id":"r1"}`
3. 409 `{"detail":"insufficient_stock"}`
4. 204 (пустое тело)
5. 201 `{"id":"r2"}`
6. 200 `{"available":{"A":4},"active_ids":["r2"]}`

## Проверки

```sh
python -m pytest -q
ruff check .
```

## GitHub Actions

После создания PR заменить заполнители реальными ссылками на два запуска одного PR:

- Неуспешный запуск: TODO
- Успешный запуск после исправления: TODO

После слияния проверить успешный CI в основной ветке и сдать ссылку на репозиторий и SHA коммита.
