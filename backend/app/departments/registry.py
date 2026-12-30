from app.departments import facilities, finance, hr, it
from app.departments.base import DepartmentConfig
from app.schemas.triage import Department

DEPARTMENTS: dict[Department, DepartmentConfig] = {
    cfg.id: cfg for cfg in (it.CONFIG, hr.CONFIG, finance.CONFIG, facilities.CONFIG)
}
