

from fastapi import HTTPException

from app.core.security import verify_password, hash_password, create_access_token
from app.models.user import User, UserCreate
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, repo: UserRepository):
        self.repo = repo
        
    def register(self, payload: UserCreate) -> User:
        if self.repo.get_user_by_email(payload.email):
            raise HTTPException(status_code=400, detail="Email already registered")
        
        user = User(
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=hash_password(payload.password),
        )
        
        return self.repo.create(user)
    
    
    def login(self, email: str, password: str) -> str:
        user = self.repo.get_user_by_email(email)
        if not user:
            raise HTTPException(status_code=400, detail="Invalid email or password")
        
        if not verify_password(password, user.hashed_password):
            raise HTTPException(status_code=400, detail="Invalid email or password")
        
        token = create_access_token({"sub": str(user.id)})
        return token