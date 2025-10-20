# Currency Exchange Service

> A technical assignment for ioka.

This is a RESTful service for managing currency accounts and performing transfers between them with currency conversion. The project is built using Python, FastAPI, and follows Clean Architecture principles to a high standard.

## Tech Stack

*   **Framework**: FastAPI
*   **Database**: PostgreSQL (for production), SQLite (for development/testing)
*   **Messaging**: RabbitMQ (for asynchronous tasks like notifications)
*   **ORM**: SQLAlchemy with Alembic for database migrations
*   **Containerization**: Docker & Docker Compose
*   **Architecture**: Clean Architecture, Unit of Work Pattern

## Key Features

*   **Account Management**: Create and manage user accounts in different currencies, and deposit funds.
*   **Atomic Transfers**: Perform transfers between accounts with currency conversion. All database operations are atomic, ensuring data integrity.
*   **Asynchronous Notifications**: Upon a successful transfer, a message is sent to a RabbitMQ queue for asynchronous processing (e.g., sending an email or push notification).
*   **Structured Error Handling**: The API returns clear, structured, and multilingual (EN/RU) error messages.
*   **Comprehensive Testing**: The project includes a multi-layered test suite covering the full testing pyramid:
    *   **Unit Tests**: For isolated business logic in use cases.
    *   **Integration Tests**: For the full API-to-Database and API-to-Messaging workflows.
*   **Self-Documenting API**: Interactive API documentation is available via Swagger UI.

## Architecture Overview

The project follows the principles of **Clean Architecture** to create a decoupled, testable, and maintainable system. The code is organized into four main layers:

1.  **`domain`**: Contains the core business logic, entities (like `Account`, `Transaction`), and repository interfaces. This layer is completely independent of any framework or infrastructure.
2.  **`application`**: Contains the application-specific business rules (use cases) and service interfaces (e.g., for notifications or UoW). It orchestrates the flow of data between the domain and the infrastructure.
3.  **`infrastructure`**: Provides concrete implementations for the interfaces defined in the application layer. This includes database repositories, the RabbitMQ client, etc.
4.  **`api` (Presentation)**: The entry point to the application. This layer is responsible for handling HTTP requests (using FastAPI), presenting data, and translating application-specific exceptions into structured HTTP error responses.

### Core Patterns Implemented

*   **Unit of Work (UoW)**: The service uses the UoW pattern to group all database operations for a single business transaction (like a transfer) into one atomic unit. This guarantees that all changes are either committed together or rolled back together, ensuring data consistency.
*   **Centralized Exception Handling**: A global exception handler in the API layer catches custom business exceptions (e.g., `InsufficientFunds`) and maps them to user-friendly, structured JSON error responses with multilingual support.

## Getting Started

### Prerequisites

*   Docker
*   Docker Compose

### Running the Service

1.  **Build and Run the Containers**:
    From the root of the project, run the following command. This will build the FastAPI application image and start all the necessary services (app, database, RabbitMQ).
    ```bash
    docker-compose up --build -d
    ```

2.  **Apply Database Migrations**:
    Once the containers are running, create the tables in the database by applying the Alembic migrations:
    ```bash
    docker-compose exec app alembic upgrade head
    ```

    The service is now running and available at `http://localhost:8000`.

## API Usage

You can interact with the API via the **Interactive Docs (Swagger UI)** at `http://localhost:8000/docs` or using a client like `curl`.

### Example `curl` Workflow

*Replace the `ACCOUNT_ID_...` and `TRANSACTION_ID` variables in the commands as you go.*

**1. Create Accounts**
```bash
# Create a USD account
curl -X 'POST' 'http://localhost:8000/accounts/' -H 'Content-Type: application/json' -d '{"user_id": "101", "currency": "USD"}'

# Create a EUR account
curl -X 'POST' 'http://localhost:8000/accounts/' -H 'Content-Type: application/json' -d '{"user_id": "102", "currency": "EUR"}'
```
*Copy the `id` from the responses for the next steps. Let\'s call them `ACCOUNT_ID_USD` and `ACCOUNT_ID_EUR`.*

**2. Deposit Funds**
```bash
# Deposit $1000 into the USD account
curl -X 'POST' "http://localhost:8000/accounts/${ACCOUNT_ID_USD}/deposit" -H 'Content-Type: application/json' -d '{"amount": 1000}'
```

**3. Make a Transfer**
```bash
# Transfer $100 from USD to EUR
curl -X 'POST' 'http://localhost:8000/transfers/' -H 'Content-Type: application/json' -d \
'{ 
  "source_account_id": "'"${ACCOUNT_ID_USD}""'",
  "destination_account_id": "'"${ACCOUNT_ID_EUR}""'",
  "amount_sent": 100,
  "currency_sent": "USD",
  "currency_received": "EUR"
}'
```
*Copy the `id` from the response. Let\'s call it `TRANSACTION_ID`.*

**4. Get Transaction Status**
```bash
# Check the status of the transfer
curl -X 'GET' "http://localhost:8000/transfers/${TRANSACTION_ID}"
```
The response will show the details of the `completed` transaction.

### Example Error Response

If you try to make a transfer with insufficient funds, the API will return a `400 Bad Request` with a structured error body:
```json
{
  "code": "INSUFFICIENT_FUNDS",
  "detail_en": "Insufficient funds for the transfer.",
  "detail_ru": "Недостаточно средств для совершения перевода."
}
```