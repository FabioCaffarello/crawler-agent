PROJECT_NAME = crawler-agent
PYTHON_RUN = uv run
version?=latest
REGISTRY = fabiocaffarello
IMAGE_NAME = $(REGISTRY)/$(PROJECT_NAME):$(version)

SRC_DIR = src
TEST_DIR = tests

image:
	docker build -t $(IMAGE_NAME) .

stop:
	docker compose down

start: stop image
	docker compose up -d

check-integration: stop image start
	docker compose run --rm --entrypoint="/app/hack/check-integration.sh" $(PROJECT_NAME)

logs:
	docker logs -f $(PROJECT_NAME)
	
unit-test:
	$(PYTHON_RUN) pytest $(TEST_DIR)/unit

lint:
	$(PYTHON_RUN) ruff check $(SRC_DIR) $(TEST_DIR)

format:
	$(PYTHON_RUN) ruff format $(SRC_DIR) $(TEST_DIR)

typecheck:
	$(PYTHON_RUN) mypy $(SRC_DIR) $(TEST_DIR)

shell:
	$(PYTHON_RUN) python
