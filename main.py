from fastapi import FastAPI, HTTPException, status, Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uvicorn

# 1. Инициализация приложения FastAPI
# Это создает основной объект нашего API. Мы также задаем заголовок и описание,
# которые будут отображаться в автоматически генерируемой документации (Swagger UI).
app = FastAPI(
    title="Супер API",
    description="Очень крутое и быстрое API для управления задачами.",
    version="1.0.0"
)

# 2. Модели данных (Pydantic)
# Pydantic автоматически проверяет типы данных, которые отправляют пользователи.
# Если пользователь отправит неверные данные (например, строку вместо числа), API вернет красивую ошибку.

class TaskCreate(BaseModel):
    """Модель для создания новой задачи"""
    title: str = Field(..., title="Название задачи", min_length=3, max_length=50)
    description: Optional[str] = Field(None, title="Описание задачи", max_length=200)

class TaskUpdate(BaseModel):
    """Модель для обновления существующей задачи"""
    title: Optional[str] = Field(None, title="Название задачи", min_length=3, max_length=50)
    description: Optional[str] = Field(None, title="Описание задачи", max_length=200)
    completed: Optional[bool] = None

class TaskResponse(BaseModel):
    """Модель для отправки ответа пользователю"""
    id: int
    title: str
    description: Optional[str] = None
    completed: bool

# 3. Имитация базы данных (в памяти)
# В реальном проекте здесь будет подключение к PostgreSQL, MySQL или SQLite.
fake_database = {}
current_id = 1

# 4. Эндпоинты (Маршруты API)

@app.get("/", tags=["Общие"])
async def root_endpoint():
    """Корневой эндпоинт, приветствующий пользователя"""
    return {
        "message": "Добро пожаловать в Супер API!",
        "docs_url": "Перейдите на http://127.0.0.0:8000/docs для просмотра документации."
    }

@app.post("/tasks/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, tags=["Задачи"])
async def create_task(task: TaskCreate):
    """
    Создать новую задачу.
    """
    global current_id
    new_task = TaskResponse(
        id=current_id,
        title=task.title,
        description=task.description,
        completed=False
    )
    fake_database[current_id] = new_task
    current_id += 1
    return new_task

@app.get("/tasks/", response_model=List[TaskResponse], tags=["Задачи"])
async def get_all_tasks():
    """
    Получить список всех задач.
    """
    return list(fake_database.values())

@app.get("/tasks/{task_id}", response_model=TaskResponse, tags=["Задачи"])
async def get_task_by_id(task_id: int = Path(..., title="ID задачи для поиска", ge=1)):
    """
    Получить конкретную задачу по ее ID.
    """
    if task_id not in fake_database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача с ID {task_id} не найдена."
        )
    return fake_database[task_id]

@app.put("/tasks/{task_id}", response_model=TaskResponse, tags=["Задачи"])
async def update_task(task_update: TaskUpdate, task_id: int = Path(..., ge=1)):
    """
    Обновить существующую задачу.
    """
    if task_id not in fake_database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена"
        )
    
    # Получаем текущую задачу
    current_task = fake_database[task_id]
    
    # Обновляем только те поля, которые были переданы (не None)
    update_data = task_update.model_dump(exclude_unset=True)
    
    # Создаем обновленную копию
    updated_task = current_task.model_copy(update=update_data)
    fake_database[task_id] = updated_task
    
    return updated_task

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Задачи"])
async def delete_task(task_id: int = Path(..., ge=1)):
    """
    Удалить задачу по ID.
    """
    if task_id not in fake_database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена"
        )
    del fake_database[task_id]
    return # Для 204 No Content возвращать данные не нужно

# 5. Запуск сервера (Только при прямом запуске файла)
if __name__ == "__main__":
    print("Запуск сервера на http://127.0.0.1:8000")
    print("Документация Swagger UI: http://127.0.0.1:8000/docs")
    uvicorn.run(app, host="127.0.0.1", port=8000)