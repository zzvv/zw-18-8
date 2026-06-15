from sqlalchemy import Column, Integer, String, DateTime, DECIMAL, Text, Boolean, ForeignKey, Enum, func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    DISPATCHER = "dispatcher"
    DRIVER = "driver"
    FINANCE = "finance"

class VehicleStatus(str, enum.Enum):
    AVAILABLE = "available"
    ON_DUTY = "on_duty"
    IN_REPAIR = "in_repair"
    SCRAPPED = "scrapped"

class DispatchStatus(str, enum.Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class MaintenanceType(str, enum.Enum):
    MAINTENANCE = "maintenance"
    REPAIR = "repair"
    ANNUAL_INSPECTION = "annual_inspection"
    INSURANCE = "insurance"

class MaintenanceStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    OVERDUE = "overdue"

class ExpenseType(str, enum.Enum):
    FUEL = "fuel"
    REPAIR = "repair"
    TOLL = "toll"
    PARKING = "parking"
    INSURANCE = "insurance"
    OTHER = "other"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    real_name = Column(String(50))
    phone = Column(String(20))
    role = Column(Enum(UserRole), default=UserRole.DRIVER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

class Vehicle(Base):
    __tablename__ = "vehicles"
    id = Column(Integer, primary_key=True, index=True)
    plate_no = Column(String(20), unique=True, nullable=False)
    brand = Column(String(50))
    model = Column(String(50))
    color = Column(String(20))
    vin = Column(String(30))
    engine_no = Column(String(30))
    displacement = Column(String(10))
    fuel_type = Column(String(20), default="汽油")
    fuel_consumption_std = Column(DECIMAL(5, 2), default=0)
    purchase_date = Column(DateTime)
    initial_mileage = Column(Integer, default=0)
    current_mileage = Column(Integer, default=0)
    annual_inspection_date = Column(DateTime)
    insurance_date = Column(DateTime)
    status = Column(Enum(VehicleStatus), default=VehicleStatus.AVAILABLE)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

class Driver(Base):
    __tablename__ = "drivers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    phone = Column(String(20))
    license_no = Column(String(30), unique=True)
    license_type = Column(String(20))
    issue_date = Column(DateTime)
    expiry_date = Column(DateTime)
    entry_date = Column(DateTime)
    safety_score = Column(Integer, default=100)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

class DispatchOrder(Base):
    __tablename__ = "dispatch_orders"
    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(50), unique=True, nullable=False)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"))
    driver_id = Column(Integer, ForeignKey("drivers.id"))
    applicant_name = Column(String(50))
    applicant_dept = Column(String(50))
    destination = Column(String(200), nullable=False)
    purpose = Column(String(200))
    planned_start = Column(DateTime)
    planned_end = Column(DateTime)
    actual_start = Column(DateTime)
    actual_end = Column(DateTime)
    start_mileage = Column(Integer)
    end_mileage = Column(Integer)
    fuel_cost = Column(DECIMAL(10, 2), default=0)
    toll_cost = Column(DECIMAL(10, 2), default=0)
    parking_cost = Column(DECIMAL(10, 2), default=0)
    status = Column(Enum(DispatchStatus), default=DispatchStatus.PENDING)
    remark = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    vehicle = relationship("Vehicle")
    driver = relationship("Driver")

class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"
    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    maintenance_type = Column(Enum(MaintenanceType), nullable=False)
    scheduled_date = Column(DateTime)
    actual_date = Column(DateTime)
    mileage = Column(Integer)
    cost = Column(DECIMAL(10, 2), default=0)
    content = Column(Text)
    provider = Column(String(100))
    status = Column(Enum(MaintenanceStatus), default=MaintenanceStatus.SCHEDULED)
    created_at = Column(DateTime, server_default=func.now())
    vehicle = relationship("Vehicle")

class Expense(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    expense_type = Column(Enum(ExpenseType), nullable=False)
    amount = Column(DECIMAL(10, 2), default=0)
    date = Column(DateTime)
    mileage = Column(Integer)
    remark = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    vehicle = relationship("Vehicle")
