from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..models.database import get_db
from ..models.nos import Nos_Infraestrutura
from ..services.auth import get_current_user_from_cookie
from pydantic import BaseModel, ConfigDict
import re

router = APIRouter(prefix="/api/nos", tags=["Nos_Infraestrutura"], dependencies=[Depends(get_current_user_from_cookie)])

# Pydantic schemas para validação
class NoCreate(BaseModel):
    hostname: str
    ip: str
    tipo_stack: str
    status_ativo: bool = True

class NoResponse(NoCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

def validar_ip(ip: str):
    padrao_ipv4 = re.compile(r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$")
    if not padrao_ipv4.match(ip):
        raise HTTPException(status_code=400, detail="IPv4 inválido.")

@router.post("/", response_model=NoResponse, status_code=status.HTTP_201_CREATED)
def criar_no(no: NoCreate, db: Session = Depends(get_db)):
    validar_ip(no.ip)
    
    no_existente = db.query(Nos_Infraestrutura).filter(Nos_Infraestrutura.hostname == no.hostname).first()
    if no_existente:
        raise HTTPException(status_code=400, detail="Hostname já cadastrado.")
    
    novo_no = Nos_Infraestrutura(
        hostname=no.hostname,
        ip=no.ip,
        tipo_stack=no.tipo_stack,
        status_ativo=no.status_ativo
    )
    db.add(novo_no)
    db.commit()
    db.refresh(novo_no)
    return novo_no

@router.get("/", response_model=list[NoResponse])
def listar_nos(db: Session = Depends(get_db)):
    return db.query(Nos_Infraestrutura).all()

@router.delete("/{no_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_no(no_id: int, db: Session = Depends(get_db)):
    no = db.query(Nos_Infraestrutura).filter(Nos_Infraestrutura.id == no_id).first()
    if not no:
        raise HTTPException(status_code=404, detail="Nó não encontrado.")
    db.delete(no)
    db.commit()
    return None
