# Variables for control
PYTHON_EXECUTABLE := python
PYTHON_SCRIPT := DE_Test_Task_Pre_Internship/pipeline/pipeline.py
DOCKER_COMPOSE := docker-compose

# Runs the entire pipeline
.PHONY: run
run:
	@echo "--- Running a full pipeline ---"
	$(PYTHON_EXECUTABLE) $(PYTHON_SCRIPT) --step full

# Starts the database container
.PHONY: docker-up
docker-up:
	@echo "--- Starting the database container ---"
	$(DOCKER_COMPOSE) up -d

# Stops and removes the database container
.PHONY: docker-down
docker-down:
	@echo "--- Stopping the database container ---"
	$(DOCKER_COMPOSE) down

# Cleans data and report folders
.PHONY: clean
clean:
	@echo "--- Deleting generated files ---"
	@rm -rf data/processed/* data/raw/* reports/*
	@echo "Cleaning completed."

# Starts the pipeline and the Docker container
.PHONY: start
start: docker-up run

# Full cycle - start, run, clean, stop
.PHONY: all
all: start clean docker-down
