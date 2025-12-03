"""
SQLAlchemy models for the application.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Result(Base):
    """Result model for storing task results."""
    
    __tablename__ = "results"
    
    id = Column(Integer, primary_key=True, index=True)
    value = Column(Integer, nullable=False)
    task_id = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<Result(id={self.id}, value={self.value}, task_id={self.task_id})>"
