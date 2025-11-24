from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Any, Dict, Optional
import uuid
from app.models.JSONInput import JSONInput
from app.core.database import get_db
from app.schemas.schema_inference import SchemaInferenceService

router = APIRouter()


class SchemaInferenceRequest(BaseModel):
    raw_json: Dict[str, Any]
    project_id: Optional[str] = None


@router.post("/infer/create")
def infer_schema(request: SchemaInferenceRequest, db: Session = Depends(get_db)):
    """Infer schema from JSON data in request body"""

    if not request.project_id:
        raise HTTPException(status_code=400, detail="project_id is required")

    try:
        project_id = uuid.UUID(request.project_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid project_id format")

    service = SchemaInferenceService(db, project_id)
    result = service.infer(request.raw_json)

    return {"status": "success", "schema": result}


@router.post("/infer/{json_input_id}/get")
def infer_schema_from_db(json_input_id: str, db: Session = Depends(get_db)):
    """Infer schema from existing JSON input record in database"""

    try:
        input_id = uuid.UUID(json_input_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid json_input_id format")

    db_json = db.query(JSONInput).filter(JSONInput.id == input_id).first()

    if not db_json:
        raise HTTPException(status_code=404, detail="JSONInput record not found")

    service = SchemaInferenceService(db, db_json.project_id)
    result = service.infer(db_json.raw_json)

    return {"status": "success", "schema": result}
