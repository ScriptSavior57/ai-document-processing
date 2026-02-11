import json

import boto3

from app.db.models.drawing import Drawing
from app.db.models.drawing_equipment import DrawingEquipment
from app.db.models.drawing_figure import DrawingFigure
from app.db.models.drawing_floor import DrawingFloor
from app.db.models.drawing_room import DrawingRoom
from app.db.models.equipment import Equipment
from app.db.models.equipment_figure import EquipmentFigure
from app.db.models.equipment_room import EquipmentRoom
from app.db.models.floor import Floor
from app.db.models.floor_room import FloorRoom
from app.db.models.room import Room
from app.db.models.table_figure import TableFigure
from app.db.session import DBSession


class ProjectDataMigrator:
    BUCKET_NAME = "my-bucket" ##needs to change according to the real name this is from .dev

    def __init__(self, job_id: str):
        self.job_id = job_id
        self.s3 = boto3.client('s3')

    async def load_json_from_s3(self):
        key = f"jobs/{self.job_id}/drawing.json"
        response = self.s3.get_object(Bucket=self.BUCKET_NAME, Key=key)
        content = response['Body'].read().decode('utf-8')
        return json.loads(content)

    async def migrate(self):
        data = await self.load_json_from_s3()
        db = DBSession()

        try:
            db.bulk_save_objects([Drawing(**d) for d in data.get("drawings", [])])
            db.bulk_save_objects([Floor(**d) for d in data.get("floors", [])])
            db.bulk_save_objects([Room(**d) for d in data.get("rooms", [])])
            db.bulk_save_objects([TableFigure(**d) for d in data.get("table_figures", [])])
            db.bulk_save_objects([Equipment(**d) for d in data.get("equipments", [])])

            db.bulk_save_objects([DrawingFloor(**d) for d in data.get("drawingToFloor", [])])
            db.bulk_save_objects([DrawingRoom(**d) for d in data.get("drawingToRoom", [])])
            db.bulk_save_objects([DrawingFigure(**d) for d in data.get("drawingToFigure", [])])
            db.bulk_save_objects([DrawingEquipment(**d) for d in data.get("drawingToEquipment", [])])
            db.bulk_save_objects([FloorRoom(**d) for d in data.get("roomToFloor", [])])
            db.bulk_save_objects([EquipmentRoom(**d) for d in data.get("roomToEquipment", [])])
            db.bulk_save_objects([EquipmentFigure(**d) for d in data.get("figureToEquipment", [])])

            db.commit()
            return {"migrated": True}
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()
