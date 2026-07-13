from sqlalchemy import Column, Integer, String, Boolean
from .database import Base

class Nos_Infraestrutura(Base):
    __tablename__ = "nos_infraestrutura"

    id = Column(Integer, primary_key=True, index=True)
    hostname = Column(String, unique=True, index=True, nullable=False)
    ip = Column(String, nullable=False)
    tipo_stack = Column(String, nullable=False)
    status_ativo = Column(Boolean, default=True)
