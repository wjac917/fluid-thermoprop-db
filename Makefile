.PHONY: help install init test clean db-up db-down db-logs import-example

help:
	@echo "FTPLD - Fluid Thermophysical Property Literature Database"
	@echo ""
	@echo "Usage:"
	@echo "  make install          安装 Python 依赖"
	@echo "  make init             初始化数据库 (docker-compose up -d + schema)"
	@echo "  make db-up            启动 PostgreSQL 容器"
	@echo "  make db-down          停止 PostgreSQL 容器"
	@echo "  make db-logs          查看数据库日志"
	@echo "  make test             运行单元测试"
	@echo "  make import-example   导入示例数据"
	@echo "  make clean            清理生成的缓存文件"

install:
	pip install -r requirements.txt

init: db-up
	@echo "等待数据库就绪..."
	@sleep 3
	@export PGPASSWORD=thermoprop_password && psql -h localhost -U postgres -d thermoprop -f db/schema.sql
	@export PGPASSWORD=thermoprop_password && psql -h localhost -U postgres -d thermoprop -f db/seed_property_definitions.sql
	@echo "✓ 数据库初始化完成"
	@echo ""
	@echo "连接信息："
	@echo "  Host: localhost"
	@echo "  Port: 5432"
	@echo "  Database: thermoprop"
	@echo "  User: postgres"
	@echo "  Password: thermoprop_password"

db-up:
	docker-compose up -d
	@echo "✓ PostgreSQL 已启动"

db-down:
	docker-compose down

db-logs:
	docker-compose logs -f postgres

test:
	PYTHONPATH=src pytest tests/ -v

import-example: export DB_CONFIG=config/database.ini
	python src/importer.py --dry-run examples/01_literature.csv
	python src/importer.py --dry-run examples/02_substance_r1234yf.csv

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
