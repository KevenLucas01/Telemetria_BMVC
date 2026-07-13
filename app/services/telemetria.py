import math
import random
import asyncio
import json
from datetime import datetime

class TelemetriaService:
    def __init__(self):
        self.clientes = set()
        self._lock = asyncio.Lock()
        self.tempo_t = 0.0

    async def conectar(self, websocket):
        await websocket.accept()
        async with self._lock:
            self.clientes.add(websocket)

    async def desconectar(self, websocket):
        async with self._lock:
            self.clientes.discard(websocket)

    async def broadcast(self, mensagem: str):
        async with self._lock:
            clientes_ativos = list(self.clientes)
            
        for cliente in clientes_ativos:
            try:
                await cliente.send_text(mensagem)
            except Exception:
                await self.desconectar(cliente)

    def calcular_carga(self, base: float, amplitude: float) -> float:
        """Equação estocástica: onda senoidal + ruído contido em [0, 100]"""
        ruido = random.uniform(-5.0, 5.0)
        carga = base + (amplitude * math.sin(self.tempo_t)) + ruido
        return max(0.0, min(100.0, round(carga, 2)))

    async def iniciar_loop(self, get_db_func):
        """Loop infinito de geração e envio de telemetria (Broadcast a cada 1s)"""
        while True:
            from ..models.nos import Nos_Infraestrutura
            
            db = next(get_db_func())
            try:
                nos_ativos = db.query(Nos_Infraestrutura).filter(Nos_Infraestrutura.status_ativo == True).all()
                dados = []
                timestamp = datetime.utcnow().isoformat()
                
                for no in nos_ativos:
                    base_cpu = 40 + (no.id % 10) * 2
                    amp_cpu = 20 + (no.id % 5)
                    cpu_load = self.calcular_carga(base_cpu, amp_cpu)

                    base_ram = 50 + (no.id % 8) * 3
                    amp_ram = 15 + (no.id % 4)
                    ram_load = self.calcular_carga(base_ram, amp_ram)

                    dados.append({
                        "id": no.id,
                        "timestamp": timestamp,
                        "cpu_load": cpu_load,
                        "ram_load": ram_load
                    })
                
                if self.clientes and dados:
                    await self.broadcast(json.dumps(dados))
                    
            except Exception as e:
                print(f"Erro no loop de telemetria: {e}")
            finally:
                db.close()
                
            self.tempo_t += 0.5
            await asyncio.sleep(1)

# Instância Singleton
telemetria_service = TelemetriaService()
