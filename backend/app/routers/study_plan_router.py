"""
StudyPlanRouter — Study Planning Engine endpoints.
"""
from fastapi import Depends, HTTPException, status

from app.routers.base_router import BaseRouter
from app.schemas.study_plan_schemas import (
    PlanRequestSchema, PlanResponse, TaskResponse, MarkCompleteSchema,
)
from app.services.study_planner_service import StudyPlannerService
from app.repositories.study_plan_repository import StudyPlanRepository
from app.repositories.topic_repository import TopicRepository
from app.core.dependencies import (
    get_study_planner_service,
    get_study_plan_repository,
    get_topic_repository,
    get_current_user,
)
from app.models.student import StudentModel


class StudyPlanRouter(BaseRouter):
    def __init__(self):
        super().__init__(prefix="/plan", tags=["Study Planner"])

    def register_routes(self) -> None:
        self.router.add_api_route(
            "/generate", self.generate, methods=["POST"],
            response_model=PlanResponse, status_code=status.HTTP_201_CREATED,
        )
        self.router.add_api_route(
            "/{plan_id}", self.get_plan, methods=["GET"], response_model=PlanResponse,
        )
        self.router.add_api_route(
            "/{plan_id}/complete", self.mark_complete, methods=["PATCH"],
            status_code=status.HTTP_204_NO_CONTENT,
        )

    def generate(
        self,
        body: PlanRequestSchema,
        current_user: StudentModel = Depends(get_current_user),
        planner_service: StudyPlannerService = Depends(get_study_planner_service),
        topic_repo: TopicRepository = Depends(get_topic_repository),
    ) -> PlanResponse:
        subject_ids = []
        for subject_name in body.subjects:
            subject = topic_repo.get_subject_by_name(subject_name)
            if subject is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=(
                        f"Subject '{subject_name}' not found. Upload a syllabus for this "
                        "subject first via POST /syllabus/upload."
                    ),
                )
            subject_ids.append(subject.subject_id)

        plan = planner_service.generate_plan(
            student_id=current_user.student_id,
            exam_date=body.exam_date,
            daily_hrs=body.daily_hours,
            subjects=subject_ids,
            plan_name=body.plan_name or "My Study Plan",
        )
        return self._to_response(plan)

    def get_plan(
        self,
        plan_id: str,
        current_user: StudentModel = Depends(get_current_user),
        plan_repo: StudyPlanRepository = Depends(get_study_plan_repository),
    ) -> PlanResponse:
        plan = plan_repo.get_by_id(plan_id)
        if plan is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Study plan not found.")
        return self._to_response(plan)

    def mark_complete(
        self,
        plan_id: str,
        body: MarkCompleteSchema,
        current_user: StudentModel = Depends(get_current_user),
        planner_service: StudyPlannerService = Depends(get_study_planner_service),
        plan_repo: StudyPlanRepository = Depends(get_study_plan_repository),
    ) -> None:
        plan = plan_repo.get_by_id(plan_id)
        if plan is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Study plan not found.")
        planner_service.mark_topic_complete(plan_id, body.topic_id)
        return None

    def _to_response(self, plan) -> PlanResponse:
        return PlanResponse(
            plan_id=plan.plan_id,
            student_id=plan.student_id,
            plan_name=plan.plan_name,
            status=plan.status,
            created_at=plan.created_at,
            tasks=[TaskResponse.model_validate(t) for t in plan.tasks],
            completion_pct=plan.get_completion_pct(),
        )


study_plan_router = StudyPlanRouter().router
