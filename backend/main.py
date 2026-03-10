from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from database import engine
from models import Base
from routes import prospects, scans, relances, dashboard

# Création des tables au démarrage
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HelloTag CRM - POC IA",
    description="Mini-CRM intelligent avec scoring IA et relances automatiques pour HelloTag.",
    version="1.0.0",
)

# CORS - autorise le frontend (index.html / localhost)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Enregistrement des routes
app.include_router(prospects.router)
app.include_router(scans.router)
app.include_router(relances.router)
app.include_router(dashboard.router)


@app.get("/app")
def frontend():
    return FileResponse(os.path.join(os.path.dirname(__file__), "static", "index.html"))

@app.get("/")
def root():
    return {
        "message": "HelloTag CRM API - POC IA",
        "docs": "/docs",
        "app": "/app",
        "version": "1.0.0",
    }
