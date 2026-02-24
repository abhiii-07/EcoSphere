from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from routes.carbon import router as carbon_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(carbon_router, prefix="/carbon")

# Serve all HTML files from root folder
app.mount("/", StaticFiles(directory="templates", html=True), name="static")
