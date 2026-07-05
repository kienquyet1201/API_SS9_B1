from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime

app = FastAPI()

tasks_db = [
    {
        "id": 1,
        "title": "Thiet ke database Shop AI",
        "description": "Xay dung bang va toi uu index",
        "assignee": "QuyDev",
        "priority": 1,
        "status": "todo",
        "created_at": "2026-07-01T09:00:00Z"
    },
    {
        "id": 2,
        "title": "Code bo API Authen",
        "description": "Trien khai filter verify JWT token",
        "assignee": "FixerQ",
        "priority": 2,
        "status": "done",
        "created_at": "2026-07-01T10:00:00Z"
    }
]

# Schema

class TaskCreateSchema(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=1)
    assignee: str = Field(..., min_length=1)
    priority: int = Field(..., ge=1, le=5)


class TaskStatusUpdateSchema(BaseModel):
    status: str


# Hàm phụ

def get_time():
    return datetime.now().isoformat()


# GET /tasks

@app.get("/tasks")
def get_all_tasks(status: str = None):
    result = []

    for task in tasks_db:
        if status is not None and task["status"] != status:
            continue

        result.append(task)

    return {
        "statusCode": 200,
        "message": "Lấy danh sách công việc thành công!",
        "data": result,
        "error": None,
        "timestamp": get_time(),
        "path": "/tasks"
    }


# POST /tasks

@app.post("/tasks")
def create_task(task_in: TaskCreateSchema):
    for task in tasks_db:
        if task["title"] == task_in.title:
            raise HTTPException(
                status_code=400,
                detail="ERR-TASK-01: Title already exists."
            )

    new_task = {
        "id": len(tasks_db) + 1,
        "title": task_in.title,
        "description": task_in.description,
        "assignee": task_in.assignee,
        "priority": task_in.priority,
        "status": "todo",
        "created_at": get_time()
    }

    tasks_db.append(new_task)

    return {
        "statusCode": 201,
        "message": "Khởi tạo công việc mới thành công!",
        "data": new_task,
        "error": None,
        "timestamp": get_time(),
        "path": "/tasks"
    }


# PUT /tasks/{task_id}

@app.put("/tasks/{task_id}")
def update_task_status(
    task_id: int,
    status_in: TaskStatusUpdateSchema
):
    for task in tasks_db:
        if task["id"] == task_id:

            if task["status"] == "done":
                raise HTTPException(
                    status_code=400,
                    detail="ERR-TASK-04: Task already done."
                )

            task["status"] = status_in.status

            return {
                "statusCode": 200,
                "message": "Cập nhật tiến độ công việc thành công!",
                "data": task,
                "error": None,
                "timestamp": get_time(),
                "path": f"/tasks/{task_id}"
            }

    raise HTTPException(
        status_code=404,
        detail="ERR-TASK-03: Task not found."
    )


# Hàm tính toán

def calculate_team_metrics():
    total_tasks = len(tasks_db)

    completed_tasks = 0

    for task in tasks_db:
        if task["status"] == "done":
            completed_tasks += 1

    completion_rate = 0

    if total_tasks > 0:
        completion_rate = (completed_tasks / total_tasks) * 100

    return (
        total_tasks,
        completed_tasks,
        completion_rate
    )


# GET /tasks/analytics/dashboard

@app.get("/tasks/analytics/dashboard")
def get_dashboard_analytics():
    total_tasks, completed_tasks, completion_rate = calculate_team_metrics()

    return {
        "statusCode": 200,
        "message": "Lấy số liệu thống kê hiệu suất nhóm thành công!",
        "data": {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "completion_rate_percentage": completion_rate
        },
        "error": None,
        "timestamp": get_time(),
        "path": "/tasks/analytics/dashboard"
    }