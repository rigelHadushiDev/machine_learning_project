from fastapi import APIRouter, Depends
from dependencies import get_scoring_service
from schemas.applicant_request import  ApplicantRoleMatchRequest
from schemas.generate_score_response import GenerateScoreResponse
from services.scoring_service import ScoringService

router = APIRouter()

@router.post(
    "/job_matching",
    tags=["Job Matching Scoring"],
    summary="Calculate Candidate Suitability Score",
    description="""
        Calculates a candidate's suitability score for a job 
        posting based on user summary, total years of experience, education level and expected salary.
        """,
    response_model=GenerateScoreResponse    
)
async def calculate_score(
    payload: ApplicantRoleMatchRequest,
    scoring_service: ScoringService = Depends(get_scoring_service)
):
    result = scoring_service.calculate_final_score(payload)
    return result