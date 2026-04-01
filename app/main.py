from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.config import get_settings
from app.auth.router import router as auth_router
from app.users.router import router as users_router
from app.products.router import router as products_router
from app.cart.router import router as cart_router
from app.orders.router import router as orders_router
from app.payments.router import router as payments_router

settings = get_settings()

limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação."""
    # Startup
    print(f"🚀 {settings.APP_NAME} iniciando...")
    yield
    # Shutdown
    print(f"👋 {settings.APP_NAME} encerrando...")


app = FastAPI(
    title=settings.APP_NAME,
    description="API de E-Commerce com FastAPI, PostgreSQL e Auth JWT",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Rate Limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
origins = settings.CORS_ORIGINS.split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth_router, prefix="/api/auth", tags=["Autenticação"])
app.include_router(users_router, prefix="/api/users", tags=["Usuários"])
app.include_router(products_router, prefix="/api/products", tags=["Produtos"])
app.include_router(cart_router, prefix="/api/cart", tags=["Carrinho"])
app.include_router(orders_router, prefix="/api/orders", tags=["Pedidos"])
app.include_router(payments_router, prefix="/api/payments", tags=["Pagamentos"])


@app.get("/", tags=["Health"])
async def root():
    return {
        "app": settings.APP_NAME,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy"}
