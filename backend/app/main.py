import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'deps'))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.routers import auth, users, vehicles, drivers, dispatch, maintenance, expenses, dashboard, report

Base.metadata.create_all(bind=engine)

app = FastAPI(title="车辆调度与维保系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户"])
app.include_router(vehicles.router, prefix="/api/vehicles", tags=["车辆"])
app.include_router(drivers.router, prefix="/api/drivers", tags=["司机"])
app.include_router(dispatch.router, prefix="/api/dispatch", tags=["调度"])
app.include_router(maintenance.router, prefix="/api/maintenance", tags=["维保"])
app.include_router(expenses.router, prefix="/api/expenses", tags=["费用"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["看板"])
app.include_router(report.router, prefix="/api/report", tags=["运营报表"])

@app.get("/")
def root():
    return {"message": "车辆调度与维保系统 API"}
