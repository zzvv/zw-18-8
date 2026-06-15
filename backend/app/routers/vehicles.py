from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Vehicle
from app.schemas.schemas import VehicleOut, VehicleCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[VehicleOut])
def list_vehicles(status: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(Vehicle).filter(Vehicle.is_active == True)
    if status: q = q.filter(Vehicle.status == status)
    return q.all()

@router.post("", response_model=VehicleOut)
def create_vehicle(data: VehicleCreate, db: Session = Depends(get_db), _: Vehicle = require_role("admin", "dispatcher")):
    if db.query(Vehicle).filter(Vehicle.plate_no == data.plate_no).first():
        raise HTTPException(status_code=400, detail="车牌号已存在")
    v = Vehicle(**data.dict()); db.add(v); db.commit(); db.refresh(v); return v

@router.get("/{vid}", response_model=VehicleOut)
def get_vehicle(vid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    v = db.query(Vehicle).filter(Vehicle.id == vid, Vehicle.is_active == True).first()
    if not v: raise HTTPException(status_code=404, detail="车辆不存在")
    return v

@router.put("/{vid}", response_model=VehicleOut)
def update_vehicle(vid: int, data: VehicleCreate, db: Session = Depends(get_db), _: Vehicle = require_role("admin", "dispatcher")):
    v = db.query(Vehicle).filter(Vehicle.id == vid).first()
    if not v: raise HTTPException(status_code=404, detail="车辆不存在")
    for k, val in data.dict().items(): setattr(v, k, val)
    db.commit(); db.refresh(v); return v

@router.delete("/{vid}")
def delete_vehicle(vid: int, db: Session = Depends(get_db), _: Vehicle = require_role("admin")):
    v = db.query(Vehicle).filter(Vehicle.id == vid).first()
    if not v: raise HTTPException(status_code=404, detail="车辆不存在")
    v.is_active = False; db.commit()
    return {"message": "车辆已禁用"}
