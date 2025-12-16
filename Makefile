include .env
export

.PHONY: run start up stop down frontend frontend-% backend backend-% release

# Run using Local Environment
run:
	@echo "Running all services using local environment..."
	@mkdir -p .mem
	@($(MAKE) -C backend & echo $$! > .mem/backend.pid)
	@($(MAKE) -C frontend & echo $$! > .mem/frontend.pid)
	@wait

# Run using Local Environment in background
launch:
	@echo "Running all services using local environment in background..."
	@mkdir -p .mem
	@$(MAKE) -C backend >.mem/backend.log 2>&1 & echo $$! >> .mem/backend.pid
	@$(MAKE) -C frontend >.mem/frontend.log 2>&1 & echo $$! >> .mem/frontend.pid
	@echo "All services are running."

# Run using Docker Compose
up:
	@echo "Building and running all services using Docker Compose..."
	@docker compose up --build

# Run using Docker Compose in detached mode
start:
	@echo "Building and running all services using Docker Compose in detached mode..."
	@docker compose up -d --build
	@echo "All services are running."

# Stop all services in Local Environment
kill terminate:
	@echo "Stopping all services in local environment..."
	@if [ -f .mem/frontend.pid ]; then \
	  xargs kill < .mem/frontend.pid 2>/dev/null || true; \
	  rm -f .mem/frontend.pid; \
	fi
	@if [ -f .mem/backend.pid ]; then \
	  xargs kill < .mem/backend.pid 2>/dev/null || true; \
	  rm -f .mem/backend.pid; \
	fi
	@echo "All services have been stopped."

# Stop all services in Docker Compose
stop down:
	@echo "Stopping all services in Docker Compose..."
	@docker compose down
	@echo "All services have been stopped."

# Run backend service using Local Environment
backend backend-run: 
	@echo "Running the backend service using Local Environment..."
	@$(MAKE) -C backend

# Run specific backend service command using Local Environment
backend-% backend-run-%:
	@echo "Running $* backend service using Local Environment..."
	@$(MAKE) -C backend $*

# Run backend service using Local Environment in background
backend-launch:
	@echo "Running the backend service using Local Environment in background..."
	@mkdir -p .mem
	@$(MAKE) -C backend >> .mem/backend.log 2>&1 & echo $$! >> .mem/backend.pid
	@echo "Backend service is running."

# Run specific backend service command using Local Environment in background
backend-launch-%:
	@echo "Running $* backend service using Local Environment in background..."
	@mkdir -p .mem
	@$(MAKE) -C backend $* >> .mem/backend.log 2>&1 & echo $$! >> .mem/backend.pid
	@echo "Backend service is running."

# Run backend service using Docker Compose
backend-up:
	@echo "Building and running backend service using Docker Compose..."
	@docker compose up --build backend

# Run specific backend service command using Docker Compose
backend-up-%: backend-up

# Run backend service using Docker Compose in detached mode
backend-start:
	@echo "Building and running backend service using Docker Compose in detached mode..."
	@docker compose up -d --build backend
	@echo "Backend service is running."

# Run specific backend service command using Docker Compose in detached mode
backend-start-%: backend-start

# Stop backend service in Local Environment
backend-kill backend-terminate:
	@echo "Stopping backend service in local environment..."
	@if [ -f .mem/backend.pid ]; then \
	  xargs kill < .mem/backend.pid 2>/dev/null || true; \
	  rm -f .mem/backend.pid; \
	fi
	@echo "Backend service has been stopped."

# Stop backend service using Docker Compose
backend-stop backend-down:
	@echo "Stopping backend service using Docker Compose..."
	@docker compose stop backend
	@echo "Backend service has been stopped."

# Run backend service using Local Environment
frontend frontend-run: 
	@echo "Running the frontend service using Local Environment..."
	@$(MAKE) -C frontend

# Run specific frontend service command using Local Environment
frontend-% frontend-run-%:
	@echo "Running $* frontend service using Local Environment..."
	@$(MAKE) -C frontend $*

# Run frontend service using Local Environment in background
frontend-launch:
	@echo "Running the frontend service using Local Environment in background..."
	@mkdir -p .mem
	@$(MAKE) -C frontend >> .mem/frontend.log 2>&1 & echo $$! >> .mem/frontend.pid
	@echo "Frontend service is running."

# Run specific frontend service command using Local Environment in background
frontend-launch-%:
	@echo "Running $* frontend service using Local Environment in background..."
	@mkdir -p .mem
	@$(MAKE) -C frontend $* >> .mem/frontend.log 2>&1 & echo $$! >> .mem/frontend.pid
	@echo "Frontend service is running."

# Run frontend service using Docker Compose
frontend-up:
	@echo "Building and running frontend service using Docker Compose..."
	@docker compose up --build frontend

# Run specific frontend service command using Docker Compose
frontend-up-%: frontend-up

# Run frontend service using Docker Compose in detached mode
frontend-start:
	@echo "Building and running frontend service using Docker Compose in detached mode..."
	@docker compose up -d --build frontend
	@echo "Frontend service is running."

# Run specific frontend service command using Docker Compose in detached mode
frontend-start-%: frontend-start

# Stop frontend service in Local Environment
frontend-kill frontend-terminate:
	@echo "Stopping frontend service in local environment..."
	@if [ -f .mem/frontend.pid ]; then \
	  xargs kill < .mem/frontend.pid 2>/dev/null || true;
	  rm -f .mem/frontend.pid; \
	fi
	@echo "Frontend service has been stopped."

# Stop frontend service using Docker Compose
frontend-stop frontend-down:
	@echo "Stopping frontend service using Docker Compose..."
	@docker compose stop frontend
	@echo "Frontend service has been stopped."

# Build and push Docker images to registry
release:
	@docker login
	@docker compose build
	@docker compose push

# Clean generated files
clean: kill
	@rm -rf .mem

# Clean all generated files
clean-all: clean backend-clean frontend-clean