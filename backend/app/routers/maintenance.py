from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from app.core.database import get_db
from app.models.models import MaintenanceRecord, Vehicle
from app.schemas.schemas import MaintenanceRecordOut, MaintenanceRecordCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[MaintenanceRecordOut])
def list_maintenance(status: Optional[str] = None, vehicle_id: Optional[int] = None, db: Session = Depends(get_db)):
    q = db.query(MaintenanceRecord).order_by(MaintenanceRecord.scheduled_date.asc())
    if status: q = q.filter(MaintenanceRecord.status == status)
    if vehicle_id: q = q.filter(MaintenanceRecord.vehicle_id == vehicle_id)
    return q.all()

@router.post("", response_model=MaintenanceRecordOut)
def create_maintenance(data: MaintenanceRecordCreate, db: Session = Depends(get_db), _: MaintenanceRecord = require_role("admin", "dispatcher")):
    rec = MaintenanceRecord(**data.dict()); db.add(rec); db.commit(); db.refresh(rec); return rec

@router.post("/{mid}/complete")
def complete_maintenance(mid: int, db: Session = Depends(get_db), _: MaintenanceRecord = require_role("admin", "dispatcher")):
    rec = db.query(MaintenanceRecord).filter(MaintenanceRecord.id == mid).first()
    if not rec: raise HTTPException(status_code=404, detail="记录不存在")
    rec.status = "completed"
    rec.actual_date = datetime.now()
    db.commit(); return {"message": "维保完成"}
