document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("add-no-form");
    if (form) {
        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            const payload = {
                hostname: document.getElementById("hostname").value,
                ip: document.getElementById("ip").value,
                tipo_stack: document.getElementById("stack").value,
                status_ativo: document.getElementById("status").checked
            };

            try {
                const response = await fetch("/api/nos/", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload)
                });
                
                if (response.ok) {
                    window.location.reload();
                } else {
                    const error = await response.json();
                    alert("Erro: " + error.detail);
                }
            } catch (err) {
                console.error(err);
                alert("Falha na comunicação com o servidor.");
            }
        });
    }
});

async function deletarNo(id) {
    if(confirm("Deseja realmente remover este nó?")) {
        try {
            const response = await fetch(`/api/nos/${id}`, { method: "DELETE" });
            if (response.ok) {
                window.location.reload();
            } else {
                alert("Erro ao remover o nó.");
            }
        } catch (err) {
            console.error(err);
        }
    }
}

// WebSocket Client Configuration com Exponential Backoff
let ws = null;
let reconnectAttempts = 0;
const MAX_RECONNECT_ATTEMPTS = 5;

function connectWebSocket() {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    ws = new WebSocket(`${protocol}//${window.location.host}/ws/telemetria`);

    ws.onopen = () => {
        console.log("WebSocket conectado.");
        reconnectAttempts = 0; // Resetar contador
    };

    ws.onmessage = (event) => {
        const dados = JSON.parse(event.data);
        // Atualiza DOM Zero-Reload
        dados.forEach(no => {
            const cpuBar = document.getElementById(`cpu-${no.id}`);
            const ramBar = document.getElementById(`ram-${no.id}`);
            
            if (cpuBar) {
                cpuBar.style.width = `${no.cpu_load}%`;
                cpuBar.innerText = `${no.cpu_load}%`;
                // Muda cor baseado na carga
                if (no.cpu_load > 85) cpuBar.style.backgroundColor = '#ef4444'; // vermelho
                else if (no.cpu_load > 60) cpuBar.style.backgroundColor = '#f59e0b'; // amarelo
                else cpuBar.style.backgroundColor = '#3b82f6'; // azul
            }

            if (ramBar) {
                ramBar.style.width = `${no.ram_load}%`;
                ramBar.innerText = `${no.ram_load}%`;
                if (no.ram_load > 85) ramBar.style.backgroundColor = '#ef4444';
                else if (no.ram_load > 60) ramBar.style.backgroundColor = '#f59e0b';
                else ramBar.style.backgroundColor = '#8b5cf6'; // roxo
            }
        });
    };

    ws.onclose = () => {
        console.log("WebSocket desconectado.");
        if (reconnectAttempts < MAX_RECONNECT_ATTEMPTS) {
            const timeout = Math.pow(2, reconnectAttempts) * 1000;
            console.log(`Tentando reconectar em ${timeout}ms...`);
            setTimeout(connectWebSocket, timeout);
            reconnectAttempts++;
        }
    };

    ws.onerror = (error) => {
        console.error("Erro no WebSocket:", error);
    };
}

// Iniciar conexão apenas na view do dashboard
if (document.getElementById("nos-table")) {
    connectWebSocket();
}
