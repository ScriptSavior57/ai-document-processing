from typing import List

from sqlalchemy.orm import Session

from app.db.models.associations import BuildingJob
from app.db.models.building import Building
from app.db.models.job import Job
from app.domain.models.building_models import DomainBuildingResponseModel
from app.domain.models.job_models import DomainJobResponseModel


class BuildingJobRelationRepositoryImpl:
    def __init__(self, db: Session):
        if db is None:
            raise ValueError("db is required")
        self._db = db

    def get_jobs(self, building_id: str) -> List[DomainJobResponseModel]:
        buildings_jobs_relations = self._db.query(BuildingJob).filter(BuildingJob.building_id == building_id).all()
        job_ids = [relation.job_id for relation in buildings_jobs_relations]
        return self._db.query(Job).filter(Job.id.in_(job_ids)).all()

    def get_buildings(self, job_id: str) -> List[DomainBuildingResponseModel]:
        buildings_jobs_relations = self._db.query(BuildingJob).filter(BuildingJob.job_id == job_id).all()
        building_ids = [relation.building_id for relation in buildings_jobs_relations]
        return self._db.query(Building).filter(Building.id.in_(building_ids)).all()
