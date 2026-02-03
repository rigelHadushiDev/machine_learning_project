from typing import List
from pydantic import BaseModel


class ApplicantScore(BaseModel):
    applicant_id: str
    role_id: str
    experience_similarity_score: float
    experience_years_score: float
    education_score: float
    salary_score: float
    final_score: float


class GenerateScoreResponse(BaseModel):
    scores: List[ApplicantScore]