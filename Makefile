help:
	@echo "Доступные команды:"
	@echo ""
	@echo "Application:"
	@echo "  make docker-build"
	@echo "      Собрать Docker образы приложения"
	@echo ""
	@echo "  make docker-rebuild"
	@echo "      Пересобрать Docker образы приложения без кеша"
	@echo ""
	@echo "  make start-app-debug"
	@echo "      Запустить приложение в debug режиме"
	@echo ""
	@echo "  make start-app"
	@echo "      Запустить приложение в фоне"
	@echo ""
	@echo "  make stop-app"
	@echo "      Остановить контейнеры приложения"
	@echo ""
	@echo "  make restart-app"
	@echo "      Перезапустить контейнеры приложения"
	@echo ""
	@echo "  make logs-app"
	@echo "      Просмотр логов приложения"
	@echo ""
	@echo "  make remove-app"
	@echo "      Удалить контейнеры и volumes приложения"
	@echo ""
	@echo "Nginx:"
	@echo "  make start-nginx-debug"
	@echo "      Запустить Nginx в debug режиме"
	@echo ""
	@echo "  make start-nginx"
	@echo "      Запустить Nginx в фоне"
	@echo ""
	@echo "  make stop-nginx"
	@echo "      Остановить контейнер Nginx"
	@echo ""
	@echo "  make restart-nginx"
	@echo "      Перезапустить контейнер Nginx"
	@echo ""
	@echo "  make logs-nginx"
	@echo "      Просмотр логов Nginx"
	@echo ""
	@echo "  make remove-nginx"
	@echo "      Удалить контейнер и volumes Nginx"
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
	@echo "  make update-lifecycle bucket-name=<name>"
	@echo "      Обновить lifecycle для папки из бакета"
	@echo ""
	@echo "Files:"
	@echo "  make create-file path-file=<path> email=<email> bucket-name=<name> obj-name=<name>"
	@echo "      Загрузить файл в bucket"

docker-build:
	docker compose -f docker-compose.yml build

docker-rebuild:
	docker compose -f docker-compose.yml build --no-cache

start-app-debug:
	docker compose -f docker-compose.yml up

start-nginx-debug:
	docker compose -f docker-compose-nginx.yml up

start-app:
	docker compose -f docker-compose.yml up -d

start-nginx:
	docker compose -f docker-compose-nginx.yml up -d

stop-app:
	docker compose -f docker-compose.yml stop

stop-nginx:
	docker compose -f docker-compose-nginx.yml stop

remove-app:
	docker compose -f docker-compose.yml down -v

remove-nginx:
	docker compose -f docker-compose-nginx.yml down -v

restart-app:
	docker compose -f docker-compose.yml restart

restart-nginx:
	docker compose -f docker-compose-nginx.yml restart

logs-app:
	docker compose -f docker-compose.yml logs -f

logs-nginx:
	docker compose -f docker-compose-nginx.yml logs -f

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

update-lifecycle:
	docker exec -it links_s3_app \
		uv run bucket update-lifecycle \
		--bucket-name $(bucket-name)
