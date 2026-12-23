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
| `GET /api/books/available/` | Книги, доступные для заказа |
| `GET /api/orders/` | Заказы текущего пользователя |
| `POST /api/orders/` | Новый заказ с полями `book` и `quantity` |
| `DELETE /api/orders/{id}/` | Удаление своего заказа |

Чтобы открыть вторую страницу каталога, добавьте `?page=2`. В ответе `count` содержит общее число книг, а `results` — книги текущей страницы.

## Демонстрационный каталог

В чистую базу загрузите 11 книг и их авторов.

```bash
docker compose exec web python manage.py loaddata catalog
docker compose exec web python manage.py populate_history --auto
```

| Запрос | Что показывает |
| --- | --- |
| `GET /api/books/?author=2` | Книги Ильи Ильфа |
| `GET /api/books/?year=2022` | Издания 2022 года |
| `GET /api/books/?price_max=900` | Издания по цене до 900 включительно |
| `GET /api/books/?hardcover=true` | Издания в твёрдом переплёте |
| `GET /api/books/?available=true` | Книги, доступные для заказа |
| `GET /api/books/?author=2&available=true` | Доступные книги Ильи Ильфа |

«Двенадцать стульев» появится по одному разу и с `author=2` (Илья Ильф), и с `author=3` (Евгений Петров). Для `year=1900` ответ содержит пустой `results`.

Запрос `GET /api/books/?search=мастер` найдёт оба издания «Мастера и Маргариты» по части названия. Поиск учитывает кириллицу и работает без учёта регистра. Параметры можно совмещать, например `?search=мастер&available=true` вернёт одно доступное издание.

## Проверка заказов

Войдите в DRF и отправьте запросы через форму в [разделе заказов](http://localhost:8000/api/orders/). Книга с ID `1` из демонстрационного каталога доступна для заказа.

| Метод и адрес | Тело запроса | Ожидаемый результат |
| --- | --- | --- |
| `POST /api/orders/` | `{"book": 1, "quantity": 1}` | `201 Created` и созданный заказ |
| `POST /api/orders/` | `{"book": 1, "quantity": 0}` | `400 Bad Request` с ошибкой поля `quantity` |

Автоматические тесты запускаются на отдельной тестовой базе.

```bash
docker compose run --rm web python manage.py test
```

## Запросы с Q

Откройте `docker compose exec web python manage.py shell` после загрузки каталога.

```python
from shop.queries import new_or_hardcover_by_author, paperback_offers

list(new_or_hardcover_by_author(author_id=1, min_year=2024))
list(paperback_offers(max_price=500, min_year=2025))
```

## Админка

В [списке книг](http://localhost:8000/admin/shop/book/) найдите «Булгаков» и примените фильтр доступности. В таблице видна цена и число заказов каждой книги.

- В карточке измените цену и нажмите **История**, чтобы сравнить версии.
- Нажмите **Экспорт** в списке, чтобы скачать текущую выборку в XLSX.

## Остановка

Чтобы остановить проект, выполните `docker compose down`. Для удаления базы вместе с контейнером используйте `docker compose down --volumes`.
