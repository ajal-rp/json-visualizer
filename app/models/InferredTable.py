from sqlalchemy import String, Boolean, DateTime, Column
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base
import uuid
from datetime import timezone


class InferredTable(Base):

    __tablename__ = "inferred_tables"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(String, nullable=False)
    is_join_table = Column(Boolean, default=False)
    created_at = Column(DateTime, default=timezone.utc)
    updated_at = Column(DateTime, default=timezone.utc)
