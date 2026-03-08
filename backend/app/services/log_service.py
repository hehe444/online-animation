from sqlalchemy.orm import Session

from app.models.task_log import TaskLog


class LogService:
    def add_log(self, db: Session, task_id: str, stage: str, message: str, level: str = "info") -> TaskLog:
        log = TaskLog(task_id=task_id, stage=stage, message=message, level=level)
        db.add(log)
        db.flush()
        return log