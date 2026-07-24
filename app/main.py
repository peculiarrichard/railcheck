from fastapi import FastAPI

from app.routers import pages, reports, status

app = FastAPI(title="RailCheck")

app.include_router(reports.router)
app.include_router(status.router)
app.include_router(pages.router)
