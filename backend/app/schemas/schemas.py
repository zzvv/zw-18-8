from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginForm(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    role: str
    is_active: bool

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    password: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    role: str = "driver"

class VehicleOut(BaseModel):
    id: int
    plate_no: str
    brand: Optional[str] = None
    model: Optional[str] = None
    color: Optional[str] = None
    vin: Optional[str] = None
    engine_no: Optional[str] = None
    displacement: Optional[str] = None
    fuel_type: str
    fuel_consumption_std: Decimal
    purchase_date: Optional[datetime] = None
    initial_mileage: int
    current_mileage: int
    annual_inspection_date: Optional[datetime] = None
    insurance_date: Optional[datetime] = None
    status: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class VehicleCreate(BaseModel):
    plate_no: str
    brand: Optional[str] = None
    model: Optional[str] = None
    color: Optional[str] = None
    vin: Optional[str] = None
    engine_no: Optional[str] = None
    displacement: Optional[str] = None
    fuel_type: str = "汽油"
    fuel_consumption_std: Decimal = Decimal("0")
    purchase_date: Optional[datetime] = None
    initial_mileage: int = 0
    current_mileage: int = 0
    annual_inspection_date: Optional[datetime] = None
    insurance_date: Optional[datetime] = None

class DriverOut(BaseModel):
    id: int
    name: str
    phone: Optional[str] = None
    license_no: Optional[str] = None
    license_type: Optional[str] = None
    issue_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    entry_date: Optional[datetime] = None
    safety_score: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class DriverCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    license_no: Optional[str] = None
    license_type: Optional[str] = None
    issue_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    entry_date: Optional[datetime] = None

class DispatchOrderOut(BaseModel):
    id: int
    order_no: str
    vehicle_id: Optional[int] = None
    driver_id: Optional[int] = None
    applicant_name: Optional[str] = None
    applicant_dept: Optional[str] = None
    destination: str
    purpose: Optional[str] = None
    planned_start: Optional[datetime] = None
    planned_end: Optional[datetime] = None
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None
    start_mileage: Optional[int] = None
    end_mileage: Optional[int] = None
    fuel_cost: Decimal
    toll_cost: Decimal
    parking_cost: Decimal
    status: str
    remark: Optional[str] = None
    created_at: datetime
    vehicle: Optional[VehicleOut] = None
    driver: Optional[DriverOut] = None

    class Config:
        from_attributes = True

class DispatchOrderCreate(BaseModel):
    destination: str
    purpose: Optional[str] = None
    applicant_name: Optional[str] = None
    applicant_dept: Optional[str] = None
    planned_start: Optional[datetime] = None
    planned_end: Optional[datetime] = None

class DispatchAssign(BaseModel):
    vehicle_id: int
    driver_id: int

class DispatchStart(BaseModel):
    start_mileage: int

class DispatchComplete(BaseModel):
    end_mileage: int
    fuel_cost: Decimal = Decimal("0")
    toll_cost: Decimal = Decimal("0")
    parking_cost: Decimal = Decimal("0")

class MaintenanceRecordOut(BaseModel):
    id: int
    vehicle_id: int
    maintenance_type: str
    scheduled_date: Optional[datetime] = None
    actual_date: Optional[datetime] = None
    mileage: Optional[int] = None
    cost: Decimal
    content: Optional[str] = None
    provider: Optional[str] = None
    status: str
    created_at: datetime
    vehicle: Optional[VehicleOut] = None

    class Config:
        from_attributes = True

class MaintenanceRecordCreate(BaseModel):
    vehicle_id: int
    maintenance_type: str
    scheduled_date: Optional[datetime] = None
    actual_date: Optional[datetime] = None
    mileage: Optional[int] = None
    cost: Decimal = Decimal("0")
    content: Optional[str] = None
    provider: Optional[str] = None

class ExpenseOut(BaseModel):
    id: int
    vehicle_id: int
    expense_type: str
    amount: Decimal
    date: Optional[datetime] = None
    mileage: Optional[int] = None
    remark: Optional[str] = None
    created_at: datetime
    vehicle: Optional[VehicleOut] = None

    class Config:
        from_attributes = True

class ExpenseCreate(BaseModel):
    vehicle_id: int
    expense_type: str
    amount: Decimal
    date: Optional[datetime] = None
    mileage: Optional[int] = None
    remark: Optional[str] = None

class DashboardStats(BaseModel):
    total_vehicles: int
    available_vehicles: int
    on_duty_vehicles: int
    in_repair_vehicles: int
    total_drivers: int
    pending_dispatches: int
    completed_dispatches_today: int
    total_expenses_this_month: Decimal

class MileageTrend(BaseModel):
    date: str
    mileage: int

class ExpenseTrend(BaseModel):
    month: str
    amount: Decimal

class UpcomingMaintenance(BaseModel):
    vehicle: VehicleOut
    maintenance_type: str
    scheduled_date: Optional[datetime] = None
    days_until: int

class DashboardOut(BaseModel):
    stats: DashboardStats
    mileage_trend: List[MileageTrend]
    expense_trend: List[ExpenseTrend]
    upcoming_maintenance: List[UpcomingMaintenance]
    recent_dispatches: List[DispatchOrderOut]
