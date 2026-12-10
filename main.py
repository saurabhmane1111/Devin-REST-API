from fastapi import FastAPI, HTTPException, status

from models import Employee, EmployeeCreate, EmployeeUpdate

app = FastAPI(
    title="Employee Management API",
    description="A simple REST API for managing employees.",
    version="1.0.0",
)

employees: dict[int, Employee] = {}
_next_id = 1


@app.post(
    "/employees",
    response_model=Employee,
    status_code=status.HTTP_201_CREATED,
    tags=["employees"],
)
def create_employee(payload: EmployeeCreate) -> Employee:
    global _next_id
    employee = Employee(id=_next_id, **payload.model_dump())
    employees[employee.id] = employee
    _next_id += 1
    return employee


@app.get("/employees", response_model=list[Employee], tags=["employees"])
def list_employees() -> list[Employee]:
    return list(employees.values())


@app.get("/employees/{employee_id}", response_model=Employee, tags=["employees"])
def get_employee(employee_id: int) -> Employee:
    employee = employees.get(employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found"
        )
    return employee


@app.put("/employees/{employee_id}", response_model=Employee, tags=["employees"])
def replace_employee(employee_id: int, payload: EmployeeCreate) -> Employee:
    if employee_id not in employees:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found"
        )
    employee = Employee(id=employee_id, **payload.model_dump())
    employees[employee_id] = employee
    return employee


@app.patch("/employees/{employee_id}", response_model=Employee, tags=["employees"])
def update_employee(employee_id: int, payload: EmployeeUpdate) -> Employee:
    employee = employees.get(employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found"
        )
    updated = employee.model_copy(update=payload.model_dump(exclude_unset=True))
    employees[employee_id] = updated
    return updated


@app.delete(
    "/employees/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["employees"],
)
def delete_employee(employee_id: int) -> None:
    if employee_id not in employees:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found"
        )
    del employees[employee_id]
