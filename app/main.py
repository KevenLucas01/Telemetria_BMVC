from fastapi import FastAPI, Depends, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import asyncio
from contextlib import asynccontextmanager

from app.models.database import engine, Base, get_db
from app.models.nos import Nos_Infraestrutura
from app.controllers import nos_controller, auth_controller, ws_controller
from app.services import auth
from app.services.telemetria import telemetria_service

# Criar tabelas
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Inicializa loop assíncrono em background
    task = asyncio.create_task(telemetria_service.iniciar_loop(get_db))
    yield
    task.cancel()

app = FastAPI(title="Telemetria BMVC", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Rotas
app.include_router(nos_controller.router)
app.include_router(auth_controller.router)
app.include_router(ws_controller.router)

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"request": request})

@app.get("/login")
async def login_view(request: Request):
    user = auth.get_current_user_from_cookie_redirect(request)
    if user:
        return RedirectResponse(url="/dashboard", status_code=302)
    return templates.TemplateResponse(request=request, name="login.html", context={"request": request})

@app.get("/dashboard")
async def dashboard_view(request: Request, db: Session = Depends(get_db)):
    user = auth.get_current_user_from_cookie_redirect(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    nos = db.query(Nos_Infraestrutura).all()
    return templates.TemplateResponse(request=request, name="dashboard.html", context={"request": request, "nos": nos})
