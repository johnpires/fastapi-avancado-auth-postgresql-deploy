# 🛒 E-Commerce API - FastAPI Avançado

API completa de e-commerce construída com **FastAPI**, **PostgreSQL**, **SQLAlchemy Assíncrono** e **Docker**.

Projeto final do curso **FastAPI Avançado: Auth, PostgreSQL e Deploy** da plataforma [DestinoDev](https://destinodev.com).

## ✨ Funcionalidades

- **Autenticação JWT** com refresh tokens e OAuth2 scopes
- **Controle de acesso** por roles (ADMIN, USER)
- **Rate limiting** por IP e por usuário
- **CRUD de Produtos** com categorias, busca e paginação
- **Carrinho de Compras** persistente no banco de dados
- **Sistema de Pedidos** com status e histórico
- **Pagamentos Simulados** com webhook de confirmação
- **Migrações** com Alembic
- **Cache** com Redis
- **Testes** unitários, integração e E2E com pytest
- **Docker** e Docker Compose para ambiente completo
- **CI/CD** com GitHub Actions
- **Deploy** automatizado (Railway/Render)

## 🛠️ Tecnologias

- Python 3.11+
- FastAPI 0.110+
- SQLAlchemy 2.0 (async)
- PostgreSQL 15+
- Alembic
- Redis
- Docker & Docker Compose
- Pytest + HTTPX
- Pydantic v2
- Python-Jose (JWT)
- Passlib + Bcrypt

## 📁 Estrutura do Projeto

```
ecommerce-api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── router.py
│   │   ├── service.py
│   │   ├── dependencies.py
│   │   ├── schemas.py
│   │   └── utils.py
│   ├── users/
│   │   ├── __init__.py
│   │   ├── router.py
│   │   ├── service.py
│   │   ├── models.py
│   │   └── schemas.py
│   ├── products/
│   │   ├── __init__.py
│   │   ├── router.py
│   │   ├── service.py
│   │   ├── models.py
│   │   └── schemas.py
│   ├── cart/
│   │   ├── __init__.py
│   │   ├── router.py
│   │   ├── service.py
│   │   ├── models.py
│   │   └── schemas.py
│   ├── orders/
│   │   ├── __init__.py
│   │   ├── router.py
│   │   ├── service.py
│   │   ├── models.py
│   │   └── schemas.py
│   └── payments/
│       ├── __init__.py
│       ├── router.py
│       ├── service.py
│       └── schemas.py
├── alembic/
│   ├── env.py
│   ├── versions/
│   └── alembic.ini
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_products.py
│   ├── test_cart.py
│   ├── test_orders.py
│   └── test_payments.py
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 🚀 Como Executar

### Com Docker (Recomendado)

```bash
# Clone o repositório
git clone <repo-url>
cd ecommerce-api

# Copie as variáveis de ambiente
cp .env.example .env

# Suba os containers
docker compose up -d

# Execute as migrações
docker compose exec api alembic upgrade head

# Acesse a documentação
# http://localhost:8000/docs
```

### Sem Docker

```bash
# Crie o ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Instale as dependências
pip install -r requirements.txt

# Configure o banco de dados PostgreSQL e Redis
# Edite o arquivo .env com suas configurações

# Execute as migrações
alembic upgrade head

# Rode a aplicação
uvicorn app.main:app --reload --port 8000
```

## 🧪 Testes

```bash
# Todos os testes
pytest

# Com cobertura
pytest --cov=app --cov-report=html

# Apenas testes unitários
pytest tests/ -m unit

# Apenas testes de integração
pytest tests/ -m integration
```

## 📚 Endpoints Principais

### Auth
- `POST /api/auth/register` - Registro de usuário
- `POST /api/auth/login` - Login (retorna access + refresh token)
- `POST /api/auth/refresh` - Renovar access token

### Produtos
- `GET /api/products` - Listar produtos (com paginação e filtros)
- `GET /api/products/{id}` - Detalhes do produto
- `POST /api/products` - Criar produto (admin)
- `PUT /api/products/{id}` - Atualizar produto (admin)
- `DELETE /api/products/{id}` - Remover produto (admin)

### Carrinho
- `GET /api/cart` - Ver carrinho do usuário
- `POST /api/cart/items` - Adicionar item ao carrinho
- `PUT /api/cart/items/{id}` - Atualizar quantidade
- `DELETE /api/cart/items/{id}` - Remover item
- `DELETE /api/cart` - Limpar carrinho

### Pedidos
- `POST /api/orders` - Criar pedido a partir do carrinho
- `GET /api/orders` - Listar pedidos do usuário
- `GET /api/orders/{id}` - Detalhes do pedido
- `PATCH /api/orders/{id}/cancel` - Cancelar pedido

### Pagamentos
- `POST /api/payments/{order_id}` - Processar pagamento
- `POST /api/payments/webhook` - Webhook de confirmação

## 📄 Licença

Este projeto é parte do curso FastAPI Avançado da [DestinoDev](https://destinodev.com).
Uso livre para fins educacionais.
