from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum

class EducationLevel(str, Enum):

    BACHELOR = "BACHELOR"
    MASTER = "MASTER"
    PHD = "PHD"


EDUCATION_LEVEL_SCORES = {
    EducationLevel.BACHELOR: 0.33,
    EducationLevel.MASTER: 0.66,
    EducationLevel.PHD: 1.0,
}


class ApplicantEntry(BaseModel):
    applicantId: int = Field(
        ...,
        description="Unique identifier of the applicant."
    )
    
    userSummary: Optional[str] = Field(
        default=None,
        description="Short professional summary of the applicant."
    )
    
    yearsOfExperience: float = Field(
        ...,
        description="Total years of professional experience."
    )
    
    educationLevel: Optional[List[EducationLevel]] = Field(
        default=None,
        description="List of education levels attained by the applicant. Can be None or empty list."
    )
    
    expectedSalary: Optional[float] = Field(
        default=None,
        description="Expected salary of the applicant."
    )


class RoleEntry(BaseModel):
    roleId: int = Field(
        ...,
        description="Unique identifier of the role."
    )
    
    roleSummary: Optional[str] = Field(
        default=None,
        description="Summary or description of the role."
    )
    
    yearsOfExperienceNeeded: float = Field(
        ...,
        description="Minimum years of experience required for the role."
    )
    
    educationLevelNeeded: Optional[EducationLevel] = Field(
        default=None,
        description="Required education level for the role. Must be one of: BACHELOR, MASTER, PHD."
    )
    
    expectedSalaryNeeded: Optional[float] = Field(
        default=None,
        description="Expected salary range for the role."
    )


class ApplicantRoleMatchRequest(BaseModel):
    applicants: List[ApplicantEntry] = Field(
        ...,
        description="List of applicants to be evaluated."
    )
    
    role: RoleEntry = Field(
        ...,
        description="Role against which applicants are evaluated."
    )
