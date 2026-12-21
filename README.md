# Курсовая работа по серверной разработке

**ФИО** — Жемчугов Алексей Иванович\
**Группа** — 251-321\
**Вариант** — 04\
**Желаемая оценка** — «5»

## Книжный интернет-магазин

REST API на Django и Django REST Framework. Гости могут просматривать каталог. Покупатели входят через форму DRF и оформляют заказы на книги.

## Запуск в Docker (Рекомендуется)

```bash
docker compose up --build -d
```

Проект использует Python 3.13, Django 5.2 и DRF 3.16. При запуске контейнер применяет миграции. SQLite хранится в томе Compose `db`.

Создать пользователя для проверки входа можно командой:

```bash
docker compose exec web python manage.py createsuperuser
```

Каталог доступен на <http://localhost:8000/api/books/>. Чтобы войти, нажмите **Log in** в интерфейсе DRF. После входа на странице заказов появится форма создания.

| Метод и адрес | Назначение |
| --- | --- |
| `GET /api/books/` | Список книг по 10 на страницу, упорядоченный по названию и ID |
| `GET /api/books/{id}/` | Карточка книги |
| `GET /api/orders/` | Заказы текущего пользователя |
| `POST /api/orders/` | Новый заказ с полями `book` и `quantity` |
| `DELETE /api/orders/{id}/` | Удаление своего заказа |

Чтобы открыть вторую страницу каталога, добавьте `?page=2`. В ответе `count` содержит общее число книг, а `results` — книги текущей страницы.

## Проверка заказов

На чистой базе добавьте книгу через `docker compose exec web python manage.py shell`:

```python
from shop.models import Author, Book

author = Author.objects.create(name="Михаил Булгаков")
book = Book.objects.create(title="Мастер и Маргарита", year=1967, price="750.00")
book.authors.add(author)
print(book.pk)
```

Войдите в DRF и отправьте запросы через форму в [разделе заказов](http://localhost:8000/api/orders/). Подставьте ID добавленной книги вместо `1`.

| Метод и адрес | Тело запроса | Ожидаемый результат |
| --- | --- | --- |
| `POST /api/orders/` | `{"book": 1, "quantity": 1}` | `201 Created` и созданный заказ |
| `POST /api/orders/` | `{"book": 1, "quantity": 0}` | `400 Bad Request` с ошибкой поля `quantity` |

Автоматические тесты запускаются на отдельной тестовой базе.

```bash
docker compose run --rm web python manage.py test
```

## Остановка

Чтобы остановить проект, выполните `docker compose down`. Для удаления базы вместе с контейнером используйте `docker compose down --volumes`.
