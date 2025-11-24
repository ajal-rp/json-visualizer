import uuid
from typing import Any, Dict

from sqlalchemy.orm import Session

from app.models.InferredTable import InferredTable
from app.models.TableColumn import TableColumn
from app.models.Relationship import Relationship


class SchemaInferenceService:

    def __init__(self, db: Session, project_id: uuid.UUID):
        self.db = db
        self.project_id = project_id
        self.tables = {}
        self.relationships = []

    def infer(self, json_data: Dict[str, Any]):

        root_name = "root"
        self._process_object(root_name, json_data)
        self._save()

        return {"tables": list(self.tables.keys()), "relationships": self.relationships}

    def _process_object(self, table_name: str, obj: dict):

        if table_name not in self.tables:
            self.tables[table_name] = {"columns": set()}

        for key, value in obj.items():
            if isinstance(value, dict):

                child_table = f"{table_name}_{key}"
                self._process_object(child_table, value)
                self.relationships.append((table_name, child_table, "one_to_one"))
                continue

            if isinstance(value, list):
                if len(value) > 0 and isinstance(value[0], dict):

                    # one-to-many

                    child_table = f"{table_name}_{key}"
                    self._process_array(child_table, value)
                    self._relationships.append((table_name, child_table, "ont_to_many"))
                continue

            python_type = type(value).__name__

            sql_type = self._map_type(python_type)

            self.tables[table_name]["columns"].add((key, sql_type))

    def _process_array(self, table_name: str, arr: list):
        for item in arr:

            if isinstance(item, dict):
                self._process_object(table_name, item)

    def _map_type(self, t):

        mapping = {
            "str": "VARCHAR",
            "int": "INTEGER",
            "float": "FLOAT",
            "bool": "BOOLEAN",
        }

        return mapping.get(t, "TEXT")

    def _save(self):

        for table_name, metadata in self.tables.items():
            table = InferredTable(
                id=uuid.uuid4, project_id=self.project_id, table_name=table_name
            )

            self.db.add(table)
            self.db.commit()
            self.db.refresh(table)

            for col_name, col_type in metadata["columns"]:
                col = TableColumn(
                    id=uuid.uuid4,
                    table_id=table.id,
                    column_name=col_name,
                    data_type=col_type,
                )

                self.db.add(col)

        for from_tbl, to_tbl, rel_type in self.relationships:

            rel = Relationship(
                id=uuid.uuid4(),
                projec_id=self.project_id,
                from_table_id=self._get_table_id(from_tbl),
                to_table_id=self._get_table_id(to_tbl),
                relationship_type=rel_type,
            )
            self.db.add(rel)

        self.db.commit()

    def _get_table_id(self, table_name):
        table = self.db.query(InferredTable).filter_by(
            project_id=self.project_id, table_name=table_name
        )
        return table.id if table else None
