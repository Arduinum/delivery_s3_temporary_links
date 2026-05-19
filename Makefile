help:
	@echo "Доступные команды:"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build"
	@echo "      Собрать Docker образы"
	@echo ""
	@echo "  make docker-rebuild"
	@echo "      Пересобрать Docker образы без кеша"
	@echo ""
	@echo "  make start-app-debug"
	@echo "      Запустить приложение в debug режиме"
	@echo ""
	@echo "  make start-app"
	@echo "      Запустить приложение в фоне"
	@echo ""
	@echo "  make start-app-local-debug"
	@echo "      Запустить локальные сервисы в debug режиме"
	@echo ""
	@echo "  make start-local-app"
	@echo "      Запустить локальные сервисы в фоне"
	@echo ""
	@echo "  make stop-app"
	@echo "      Остановить контейнеры"
	@echo ""
	@echo "  make remove-app"
	@echo "      Удалить контейнеры и volumes"
	@echo ""
	@echo "Users:"
	@echo "  make create-admin name=<name> email=<email> passwd=<passwd>"
	@echo "      Создать администратора"
	@echo ""
	@echo "  make create-user name=<name> email=<email> passwd=<passwd>"
	@echo "      Создать пользователя"
	@echo ""
	@echo "Buckets:"
	@echo "  make create-buckets path-seed=<path>"
	@echo "      Создать buckets из seed YAML файла"
	@echo ""
	@echo "  make create-objectskeys path-seed=<path>"
	@echo "      Создать object keys из seed YAML файла"
	@echo ""
	@echo "Files:"
	@echo "  make create-file path-file=<path> email=<email> bucket-name=<name> obj-name=<name>"
	@echo "      Загрузить файл в bucket"

docker-build:
	docker compose build

docker-rebuild:
	docker compose build --no-cache

start-app-debug:
	docker compose up

start-app:
	docker compose up -d

start-app-local-debug:
	docker compose up file_db redis links_s3_app

start-local-app:
	docker compose up -d file_db redis links_s3_app

stop-app:
	docker stop links_s3_app redis-token file_db

remove-app:
	docker compose down -v

create-admin:
	docker exec -it links_s3_app \
		uv run user create-admin \
		--username $(name) \
		--email $(email) \
		--passwd $(passwd)

create-user:
	docker exec -it links_s3_app \
		uv run user create-user \
		--username $(name) \
		--email $(email) \
		--passwd $(passwd)

create-buckets:
	docker exec -it links_s3_app \
		uv run bucket create-buckets \
		--path-seed $(path-seed)

create-objectskeys:
	docker exec -it links_s3_app \
		uv run bucket create-objectskeys \
		--path-seed $(path-seed)

create-file:
	docker exec -it links_s3_app \
		uv run bucket create-file \
		--path-file $(path-file) \
		--email $(email) \
		--bucket-name $(bucket-name) \
		--obj-name $(obj-name)
