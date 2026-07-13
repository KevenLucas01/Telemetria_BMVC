import pytest
from app.services.auth import get_password_hash, verify_password
from app.services.telemetria import telemetria_service
from app.controllers.nos_controller import validar_ip
from fastapi import HTTPException

def test_criptografia_bcrypt():
    senha = "senha_super_segura"
    hash_senha = get_password_hash(senha)
    assert hash_senha != senha
    assert verify_password(senha, hash_senha) is True
    assert verify_password("senha_errada", hash_senha) is False

def test_gerador_estocastico_telemetria():
    base = 50.0
    amplitude = 30.0
    # Testar múltiplas iterações para garantir que sempre fica no intervalo [0, 100]
    for _ in range(100):
        telemetria_service.tempo_t += 0.5
        carga = telemetria_service.calcular_carga(base, amplitude)
        assert 0.0 <= carga <= 100.0

def test_validacao_entidade_ipv4():
    # IP Válido
    validar_ip("192.168.0.1")
    
    # IP Inválido (formato)
    with pytest.raises(HTTPException) as exc_info:
        validar_ip("ip_invalido")
    assert exc_info.value.status_code == 400
