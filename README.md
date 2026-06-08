# Доставка s3 временных ссылок (Delivery s3 temporary links)
Сервис, выдающий временные ссылки для хранилища s3

## Стек

- **Aioboto3** — работа с S3 (AWS SDK для Python);
- **FastApi** — веб‑фреймворк для API;
- **Granian** — ASGI‑сервер для запуска приложения;
- **Nginx** — веб‑сервер и обратный прокси (маршрутизация, TLS);
- **Redis** — хранение токенов;
- **Docker** — контейнеризация и упаковка приложения.

## Команды

### admin

- **Создать админа**: `make create-admin name=your_name email=title@example.com passwd=your_passwd`
- **Создать пользователя**: `make create-user name=your_name email=title@example.com passwd=your_passwd`

### bucket

- **Создать бакеты**: `make create-buckets path-seed='/app/shared/buckets_example.yml'`
- **Создать ключи объектов**: `make create-objectskeys path-seed='/app/shared/buckets_example.yml'`
- **Создать файл**: `make create-file path-file=path_your_file email=title@example.com bucket-name=name obj-name=name`

### Запуск приложения

- **1. Запуск приложения**: `make start-app`
- **2. Запуск nginx**: `make start-nginx`

Вместо nginx можно использовать другой веб-сервер например Caddy!

### Другие команды

- **Помощь по командам**: `make help`

## Автор

**Разработчик проекта:**

- **Имя и Фамилия** - Евгений Каддо
- **Никнейм** - Arduinum628

Подробно рассказываю о процессе написания кода приложения в своих статьях <a href="https://pressanybutton.ru/category/kawai-focus/">kawai-focus</a> на сайте <a href="https://pressanybutton.ru">Код на салфетке</a>.

<details>
  <summary>
    <strong>
      Как оформлять ветки и коммиты
    </strong>
  </summary>

Пример ветки `nickname/name_task`

- **nickname** (никнейм в github);
- **name_task** (название задачи - название карточки на yougile).

Пример коммита `refactor: renaming a variable`

- **feat:** (новая функционал кода, БЕЗ учёта функционала для сборок);
- **devops:** (функционал для сборки, - добавление, удаление и исправление);
- **fix:** (исправление ошибок функционального кода);
- **docs:** (изменения в документации);
- **style:** (форматирование, отсутствующие точки с запятой и т.п., без изменения производственного кода);
- **refactor:** (рефакторинг производственного кода, например, переименование переменной);
- **test:** (добавление недостающих тестов, рефакторинг тестов; без изменения производственного кода);
- **chore:** (обновление рутинных задач и т. д.; без изменения производственного кода).

Оформление основано на https://www.conventionalcommits.org/en/v1.0.0/
</details>
