import io
import csv
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import Vehicle, Driver, DispatchOrder, Expense, MaintenanceRecord, User
from app.routers.auth import get_current_user
from app.core.security import decode_token

router = APIRouter()


def _calc_vehicle_cost(vid, dispatches, expenses, maintenance_records, vehicles_map):
    """计算单辆车在给定数据范围内的完整运营成本"""
    v = vehicles_map.get(vid)
    if not v:
        return None

    v_dispatches = [d for d in dispatches if d.vehicle_id == vid]
    mileage = sum((d.end_mileage or 0) - (d.start_mileage or 0) for d in v_dispatches)
    dispatch_fuel = sum(float(d.fuel_cost or 0) for d in v_dispatches)
    dispatch_toll = sum(float(d.toll_cost or 0) for d in v_dispatches)
    dispatch_parking = sum(float(d.parking_cost or 0) for d in v_dispatches)

    v_expenses = [e for e in expenses if e.vehicle_id == vid]
    fuel_expense = sum(float(e.amount or 0) for e in v_expenses if e.expense_type == "fuel")
    repair_expense = sum(float(e.amount or 0) for e in v_expenses if e.expense_type == "repair")
    toll_expense = sum(float(e.amount or 0) for e in v_expenses if e.expense_type == "toll")
    parking_expense = sum(float(e.amount or 0) for e in v_expenses if e.expense_type == "parking")
    insurance_expense = sum(float(e.amount or 0) for e in v_expenses if e.expense_type == "insurance")
    other_expense = sum(float(e.amount or 0) for e in v_expenses if e.expense_type == "other")
    total_expense = sum(float(e.amount or 0) for e in v_expenses)

    v_maint = [m for m in maintenance_records if m.vehicle_id == vid]
    maint_cost = sum(float(m.cost or 0) for m in v_maint)
    maint_count = len(v_maint)

    total_fuel = fuel_expense + dispatch_fuel
    total_toll = toll_expense + dispatch_toll
    total_parking = parking_expense + dispatch_parking
    total_cost = total_expense + dispatch_fuel + dispatch_toll + dispatch_parking + maint_cost - fuel_expense - toll_expense - parking_expense

    return {
        "vehicle_id": vid,
        "plate_no": v.plate_no,
        "brand": v.brand,
        "model": v.model,
        "fuel_type": v.fuel_type,
        "current_mileage": v.current_mileage,
        "dispatch_count": len(v_dispatches),
        "total_mileage": mileage,
        "fuel_cost": round(total_fuel, 2),
        "toll_cost": round(total_toll, 2),
        "parking_cost": round(total_parking, 2),
        "repair_expense": round(repair_expense, 2),
        "insurance_expense": round(insurance_expense, 2),
        "other_expense": round(other_expense, 2),
        "maintenance_cost": round(maint_cost, 2),
        "maintenance_count": maint_count,
        "total_cost": round(total_cost, 2),
    }


def _build_report(db: Session, start_date: Optional[str], end_date: Optional[str],
                  vehicle_id: Optional[int], driver_id: Optional[int],
                  department: Optional[str]):
    sd = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
    ed = datetime.strptime(end_date, "%Y-%m-%d") if end_date else None
    if ed:
        ed = ed.replace(hour=23, minute=59, second=59)

    dispatch_q = db.query(DispatchOrder).filter(DispatchOrder.status == "completed")
    if sd:
        dispatch_q = dispatch_q.filter(DispatchOrder.actual_end >= sd)
    if ed:
        dispatch_q = dispatch_q.filter(DispatchOrder.actual_end <= ed)
    if vehicle_id:
        dispatch_q = dispatch_q.filter(DispatchOrder.vehicle_id == vehicle_id)
    if driver_id:
        dispatch_q = dispatch_q.filter(DispatchOrder.driver_id == driver_id)
    if department:
        dispatch_q = dispatch_q.filter(DispatchOrder.applicant_dept == department)
    dispatches = dispatch_q.all()

    vehicle_ids_from_dispatch = set(d.vehicle_id for d in dispatches if d.vehicle_id)
    driver_ids_from_dispatch = set(d.driver_id for d in dispatches if d.driver_id)
    dept_from_dispatch = set(d.applicant_dept for d in dispatches if d.applicant_dept)

    scoped_vehicle_ids = None
    if vehicle_id:
        scoped_vehicle_ids = {vehicle_id}
    elif driver_id or department:
        scoped_vehicle_ids = vehicle_ids_from_dispatch.copy() if vehicle_ids_from_dispatch else {-1}

    expense_q = db.query(Expense)
    if sd:
        expense_q = expense_q.filter(Expense.date >= sd)
    if ed:
        expense_q = expense_q.filter(Expense.date <= ed)
    if scoped_vehicle_ids is not None:
        expense_q = expense_q.filter(Expense.vehicle_id.in_(scoped_vehicle_ids))
    expenses = expense_q.all()

    maint_q = db.query(MaintenanceRecord).filter(MaintenanceRecord.status == "completed")
    if sd:
        maint_q = maint_q.filter(MaintenanceRecord.actual_date >= sd)
    if ed:
        maint_q = maint_q.filter(MaintenanceRecord.actual_date <= ed)
    if scoped_vehicle_ids is not None:
        maint_q = maint_q.filter(MaintenanceRecord.vehicle_id.in_(scoped_vehicle_ids))
    maintenance_records = maint_q.all()

    vehicle_ids_in_scope = set()
    for d in dispatches:
        if d.vehicle_id:
            vehicle_ids_in_scope.add(d.vehicle_id)
    for e in expenses:
        vehicle_ids_in_scope.add(e.vehicle_id)
    for m in maintenance_records:
        vehicle_ids_in_scope.add(m.vehicle_id)

    if scoped_vehicle_ids is not None:
        vehicle_ids_in_scope = vehicle_ids_in_scope & scoped_vehicle_ids

    vehicles_map = {}
    if vehicle_ids_in_scope:
        for v in db.query(Vehicle).filter(Vehicle.id.in_(vehicle_ids_in_scope)).all():
            vehicles_map[v.id] = v

    drivers_map = {}
    all_drivers = db.query(Driver).all()
    for d in all_drivers:
        drivers_map[d.id] = d

    vehicle_stats_list = []
    for vid in vehicle_ids_in_scope:
        stat = _calc_vehicle_cost(vid, dispatches, expenses, maintenance_records, vehicles_map)
        if stat:
            v_dispatches = [d for d in dispatches if d.vehicle_id == vid]
            assigned_drivers = set()
            assigned_depts = set()
            for d in v_dispatches:
                if d.driver_id:
                    assigned_drivers.add(d.driver_id)
                if d.applicant_dept:
                    assigned_depts.add(d.applicant_dept)
            driver_names = [drivers_map[did].name for did in assigned_drivers if did in drivers_map]
            dept_names = list(assigned_depts)
            stat["drivers"] = driver_names
            stat["departments"] = dept_names
            vehicle_stats_list.append(stat)

    driver_stats_list = []
    driver_ids_in_scope = driver_ids_from_dispatch
    if driver_id:
        driver_ids_in_scope = {driver_id} & driver_ids_in_scope if driver_ids_in_scope else {driver_id}

    for did in driver_ids_in_scope:
        dr = drivers_map.get(did)
        if not dr:
            continue
        d_dispatches = [d for d in dispatches if d.driver_id == did]
        d_mileage = sum((d.end_mileage or 0) - (d.start_mileage or 0) for d in d_dispatches)
        d_fuel = sum(float(d.fuel_cost or 0) for d in d_dispatches)
        d_toll = sum(float(d.toll_cost or 0) for d in d_dispatches)
        d_parking = sum(float(d.parking_cost or 0) for d in d_dispatches)
        driven_vids = set(d.vehicle_id for d in d_dispatches if d.vehicle_id)
        vehicle_names = [vehicles_map[vid].plate_no for vid in driven_vids if vid in vehicles_map]

        d_fuel_total = 0.0
        d_toll_total = 0.0
        d_parking_total = 0.0
        d_repair = 0.0
        d_insurance = 0.0
        d_other = 0.0
        d_maint_cost = 0.0
        d_maint_count = 0

        for vid in driven_vids:
            v_cost = _calc_vehicle_cost(vid, dispatches, expenses, maintenance_records, vehicles_map)
            if v_cost:
                d_fuel_total += v_cost["fuel_cost"]
                d_toll_total += v_cost["toll_cost"]
                d_parking_total += v_cost["parking_cost"]
                d_repair += v_cost["repair_expense"]
                d_insurance += v_cost["insurance_expense"]
                d_other += v_cost["other_expense"]
                d_maint_cost += v_cost["maintenance_cost"]
                d_maint_count += v_cost["maintenance_count"]

        total_d_cost = d_fuel_total + d_toll_total + d_parking_total + d_repair + d_insurance + d_other + d_maint_cost

        driver_stats_list.append({
            "driver_id": did,
            "name": dr.name,
            "phone": dr.phone,
            "dispatch_count": len(d_dispatches),
            "total_mileage": d_mileage,
            "fuel_cost": round(d_fuel_total, 2),
            "toll_cost": round(d_toll_total, 2),
            "parking_cost": round(d_parking_total, 2),
            "repair_expense": round(d_repair, 2),
            "insurance_expense": round(d_insurance, 2),
            "other_expense": round(d_other, 2),
            "maintenance_cost": round(d_maint_cost, 2),
            "maintenance_count": d_maint_count,
            "total_cost": round(total_d_cost, 2),
            "vehicles": vehicle_names,
        })

    dept_stats_list = []
    departments = dept_from_dispatch
    if department:
        departments = {department} & departments if departments else {department}

    for dept in departments:
        dept_dispatches = [d for d in dispatches if d.applicant_dept == dept]
        dept_mileage = sum((d.end_mileage or 0) - (d.start_mileage or 0) for d in dept_dispatches)
        dept_fuel = sum(float(d.fuel_cost or 0) for d in dept_dispatches)
        dept_toll = sum(float(d.toll_cost or 0) for d in dept_dispatches)
        dept_parking = sum(float(d.parking_cost or 0) for d in dept_dispatches)
        dept_vids = set(d.vehicle_id for d in dept_dispatches if d.vehicle_id)
        vehicle_names = [vehicles_map[vid].plate_no for vid in dept_vids if vid in vehicles_map]

        d_fuel_total = 0.0
        d_toll_total = 0.0
        d_parking_total = 0.0
        d_repair = 0.0
        d_insurance = 0.0
        d_other = 0.0
        d_maint_cost = 0.0
        d_maint_count = 0

        for vid in dept_vids:
            v_cost = _calc_vehicle_cost(vid, dispatches, expenses, maintenance_records, vehicles_map)
            if v_cost:
                d_fuel_total += v_cost["fuel_cost"]
                d_toll_total += v_cost["toll_cost"]
                d_parking_total += v_cost["parking_cost"]
                d_repair += v_cost["repair_expense"]
                d_insurance += v_cost["insurance_expense"]
                d_other += v_cost["other_expense"]
                d_maint_cost += v_cost["maintenance_cost"]
                d_maint_count += v_cost["maintenance_count"]

        total_dept_cost = d_fuel_total + d_toll_total + d_parking_total + d_repair + d_insurance + d_other + d_maint_cost

        dept_stats_list.append({
            "department": dept,
            "dispatch_count": len(dept_dispatches),
            "total_mileage": dept_mileage,
            "fuel_cost": round(d_fuel_total, 2),
            "toll_cost": round(d_toll_total, 2),
            "parking_cost": round(d_parking_total, 2),
            "repair_expense": round(d_repair, 2),
            "insurance_expense": round(d_insurance, 2),
            "other_expense": round(d_other, 2),
            "maintenance_cost": round(d_maint_cost, 2),
            "maintenance_count": d_maint_count,
            "total_cost": round(total_dept_cost, 2),
            "vehicles": vehicle_names,
        })

    all_vehicles = [{"id": v.id, "plate_no": v.plate_no} for v in db.query(Vehicle).filter(Vehicle.is_active == True).all()]
    all_drivers_list = [{"id": d.id, "name": d.name} for d in db.query(Driver).filter(Driver.is_active == True).all()]
    all_departments = sorted(dept_from_dispatch)

    summary = {
        "total_vehicles": len(vehicle_stats_list),
        "total_dispatches": len(dispatches),
        "total_mileage": sum(v["total_mileage"] for v in vehicle_stats_list),
        "total_fuel_cost": round(sum(v["fuel_cost"] for v in vehicle_stats_list), 2),
        "total_maintenance_cost": round(sum(v["maintenance_cost"] for v in vehicle_stats_list), 2),
        "total_cost": round(sum(v["total_cost"] for v in vehicle_stats_list), 2),
    }

    return {
        "summary": summary,
        "vehicle_stats": vehicle_stats_list,
        "driver_stats": driver_stats_list,
        "department_stats": dept_stats_list,
        "filters": {
            "vehicles": all_vehicles,
            "drivers": all_drivers_list,
            "departments": all_departments,
        },
    }


@router.get("/vehicle-operations")
def get_vehicle_operations_report(
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    vehicle_id: Optional[int] = Query(None, description="车辆ID"),
    driver_id: Optional[int] = Query(None, description="司机ID"),
    department: Optional[str] = Query(None, description="部门"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return _build_report(db, start_date, end_date, vehicle_id, driver_id, department)


@router.get("/vehicle-operations/export")
def export_vehicle_operations_report(
    request: Request,
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    vehicle_id: Optional[int] = Query(None, description="车辆ID"),
    driver_id: Optional[int] = Query(None, description="司机ID"),
    department: Optional[str] = Query(None, description="部门"),
    token: Optional[str] = Query(None, description="认证Token"),
    db: Session = Depends(get_db),
):
    from fastapi import HTTPException
    auth_header = request.headers.get("authorization", "")
    if auth_header.startswith("Bearer "):
        actual_token = auth_header[7:]
    elif token:
        actual_token = token
    else:
        raise HTTPException(status_code=401, detail="未提供认证凭据")
    payload = decode_token(actual_token)
    if not payload:
        raise HTTPException(status_code=401, detail="无效的认证凭据")
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == int(user_id), User.is_active == True).first()
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在或已被禁用")
    data = _build_report(db, start_date, end_date, vehicle_id, driver_id, department)

    output = io.StringIO()
    writer = csv.writer(output)

    header = [
        "\ufeff车牌号", "品牌", "型号", "燃料类型",
        "调度次数", "总里程(km)", "油费(元)", "过路费(元)", "停车费(元)",
        "维修费(元)", "保险费(元)", "其他费用(元)", "维保费用(元)", "维保次数",
        "总费用(元)", "关联司机", "关联部门",
    ]
    writer.writerow(header)

    for row in data["vehicle_stats"]:
        writer.writerow([
            row["plate_no"],
            row["brand"] or "",
            row["model"] or "",
            row["fuel_type"],
            row["dispatch_count"],
            row["total_mileage"],
            row["fuel_cost"],
            row["toll_cost"],
            row["parking_cost"],
            row["repair_expense"],
            row["insurance_expense"],
            row["other_expense"],
            row["maintenance_cost"],
            row["maintenance_count"],
            row["total_cost"],
            "、".join(row["drivers"]),
            "、".join(row["departments"]),
        ])

    date_range = ""
    if start_date:
        date_range += f"_{start_date}"
    if end_date:
        date_range += f"_至{end_date}"

    filename = f"车辆运营报表{date_range}.csv"
    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
