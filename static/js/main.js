// Lógica visual básica inicial (Fase 1)
document.addEventListener("DOMContentLoaded", () => {
    console.log("Telemetria BMVC: Interface carregada com sucesso.");
    
    // Adicionando um leve efeito visual na hero section
    const heroTitle = document.querySelector('.hero-section h2');
    if (heroTitle) {
        heroTitle.style.opacity = 0;
        setTimeout(() => {
            heroTitle.style.transition = "opacity 1s ease-in-out";
            heroTitle.style.opacity = 1;
        }, 100);
    }
});
