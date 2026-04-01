from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.users.models import User
from app.auth.schemas import UserRegister, UserLogin, TokenResponse, Role
from app.auth.utils import hash_password, verify_password, create_access_token, create_refresh_token, decode_token


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, data: UserRegister) -> User:
        """Registra um novo usuário."""
        # Verificar se email já existe
        result = await self.db.execute(select(User).where(User.email == data.email))
        existing = result.scalar_one_or_none()
        if existing:
            raise ValueError("Email já cadastrado")

        user = User(
            name=data.name,
            email=data.email,
            hashed_password=hash_password(data.password),
            role=Role.USER,
        )
        self.db.add(user)
        await self.db.flush()
        return user

    async def login(self, data: UserLogin) -> TokenResponse:
        """Autentica o usuário e retorna tokens JWT."""
        result = await self.db.execute(select(User).where(User.email == data.email))
        user = result.scalar_one_or_none()

        if not user or not verify_password(data.password, user.hashed_password):
            raise ValueError("Credenciais inválidas")

        token_data = {"sub": str(user.id), "email": user.email, "role": user.role}
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)

        return TokenResponse(access_token=access_token, refresh_token=refresh_token)

    async def refresh(self, refresh_token: str) -> TokenResponse:
        """Renova o access token usando um refresh token válido."""
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise ValueError("Refresh token inválido")

        user_id = payload.get("sub")
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise ValueError("Usuário não encontrado")

        token_data = {"sub": str(user.id), "email": user.email, "role": user.role}
        new_access = create_access_token(token_data)
        new_refresh = create_refresh_token(token_data)

        return TokenResponse(access_token=new_access, refresh_token=new_refresh)
