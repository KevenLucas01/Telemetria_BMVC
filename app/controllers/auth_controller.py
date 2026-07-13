from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from fastapi.responses import RedirectResponse
from ..models.database import get_db
from ..models.operador import Operador
from ..services import auth
from pydantic import BaseModel
import datetime

router = APIRouter(tags=["Autenticação"])

class LoginData(BaseModel):
    username: str
    password: str

@router.post("/api/login")
def login_api(data: LoginData, response: Response, db: Session = Depends(get_db)):
    # Seed inicial: Admin (se não houver ninguém) para avaliação
    admin = db.query(Operador).filter(Operador.username == "admin").first()
    if not admin:
        hash_admin = auth.get_password_hash("admin123")
        admin = Operador(username="admin", password_hash=hash_admin)
        db.add(admin)
        db.commit()

    operador = db.query(Operador).filter(Operador.username == data.username).first()
    if not operador or not auth.verify_password(data.password, operador.password_hash):
        raise HTTPException(status_code=401, detail="Credenciais incorretas")

    access_token = auth.create_access_token(
        data={"sub": operador.username}, expires_delta=datetime.timedelta(hours=2)
    )
    
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        max_age=7200,
        samesite="lax",
        secure=False 
    )
    return {"message": "Login efetuado com sucesso"}

@router.get("/logout")
def logout(response: Response):
    redirect = RedirectResponse(url="/login", status_code=302)
    redirect.delete_cookie("access_token")
    return redirect
