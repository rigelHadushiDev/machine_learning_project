from typing import Dict, List, Optional
import numpy as np
import math
from schemas.applicant_request import ApplicantRoleMatchRequest, EducationLevel,EDUCATION_LEVEL_SCORES
from schemas.generate_score_response import ApplicantScore, GenerateScoreResponse
from utils.text_preprocessing import  get_embeddings


class ScoringService:
    def __init__(self,model):
        self.model = model

    def calculate_education_score(
        applicant_education: Optional[List[EducationLevel]],
        role_education_needed: Optional[EducationLevel]
    ) -> float:
        # Handle case where applicant has no education data
        if applicant_education is None or len(applicant_education) == 0:
            return 0.0
        
        # Case 1: Role doesn't specify education requirement
        if role_education_needed is None:
            # Get highest education level from applicant
            highest_level = max(
                applicant_education,
                key=lambda level: EDUCATION_LEVEL_SCORES[level]
            )
            return EDUCATION_LEVEL_SCORES[highest_level]
        
        # Case 2: Role specifies education requirement
        # Check if applicant has exactly the required education
        if role_education_needed in applicant_education:
            return 1.0
        
        # Get highest education level from applicant
        highest_level = max(
            applicant_education,
            key=lambda level: EDUCATION_LEVEL_SCORES[level]
        )
        return EDUCATION_LEVEL_SCORES[highest_level]
    

    @staticmethod
    def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
        v1, v2 = np.array(vec1), np.array(vec2)
        norm_product = np.linalg.norm(v1) * np.linalg.norm(v2)
        if norm_product == 0:
            return 0.0
        return float(np.dot(v1, v2) / norm_product)

    @staticmethod
    def experience_score(candidate_exp: float, required_exp: float, steepness: float = 1.0) -> float:
        if required_exp == 0.0:
            return 1.0

        if candidate_exp >= required_exp:
            return 1.0
        
        if candidate_exp == 0.0 and required_exp > 0.0:
            return 0.0
        
        x = required_exp - candidate_exp
        score = 1 / (1 + math.exp(steepness * x))
        return min(2 * score, 1.0)  
    

    @staticmethod
    def salary_score(
        expected_salary: Optional[float], 
        expected_salary_needed: Optional[float], 
        steepness: float = 1.0
    ) -> float:
        # Both null/None case
        if expected_salary is None and expected_salary_needed is None:
            return 1.0
        
        # Expected salary provided but salary needed is null
        if expected_salary is not None and expected_salary > 0 and expected_salary_needed is None:
            return 1.0
        
        # Expected salary is null but salary needed is provided
        if expected_salary is None and expected_salary_needed is not None and expected_salary_needed > 0:
            return 0.0
        
        # Both values are provided
        # Convert to float (in case they're ints)
        salary = float(expected_salary)
        needed = float(expected_salary_needed)
        
        # If candidate's salary <= needed salary
        if salary <= needed:
            return 1.0
        
        # Calculate penalty when candidate's salary is higher than needed
        # We'll use a modified version of the sigmoid formula
        # The bigger the difference, the lower the score
        
        x = salary - needed  # Positive difference when salary is higher than needed
        score = 1 / (1 + math.exp(steepness * x))
        
        # Return adjusted score, ensuring it's between 0 and 1
        return min(2 * score, 1.0)

    # similarity score based on user and role summary similarity
    def compute_user_and_role_summary_similarity(self, user_summary: str, role_summary: str) -> float:
        embeddings = get_embeddings(self.model, [user_summary, role_summary])
        user_vector = embeddings[0]
        role_vector = embeddings[1]
        cosine_similarity = self.cosine_similarity(user_vector, role_vector)
        return round(cosine_similarity, 4) 
        
    def calculate_final_score(self, payload: ApplicantRoleMatchRequest) -> GenerateScoreResponse:
        scores = []
        
        # Extract role data once
        role = payload.role
        role_id = role.roleId
        role_summary = role.roleSummary
        years_of_experience_needed = role.yearsOfExperienceNeeded
        education_level_needed = role.educationLevelNeeded
        expected_salary_needed = role.expectedSalaryNeeded
        
        # Iterate through all applicants
        for applicant in payload.applicants:
            # Extract applicant data
            applicant_id = applicant.applicantId
            user_summary = applicant.userSummary
            years_of_experience = applicant.yearsOfExperience
            education_level = applicant.educationLevel
            expected_salary = applicant.expectedSalary

            # Compute individual scores
            similarity_score = self.compute_user_and_role_summary_similarity(
                user_summary, 
                role_summary
            )
            
            exp_score = self.experience_score(
                candidate_exp=years_of_experience, 
                required_exp=years_of_experience_needed
            )
            
            education_score = self.calculate_education_score(
                education_level, 
                education_level_needed
            )
            
            salary_score = self.salary_score(
                expected_salary, 
                expected_salary_needed
            )
            
            # Calculate final weighted score
            final_score = round((
                0.40 * similarity_score +
                0.20 * exp_score +
                0.15 * education_score +
                0.25 * salary_score
            ), 4)
            
            # Create applicant score object
            applicant_score = ApplicantScore(
                applicant_id=applicant_id,
                role_id=role_id,
                experience_similarity_score=round(similarity_score * 100, 2),
                experience_years_score=round(exp_score * 100, 2),
                education_score=round(education_score * 100, 2),
                salary_score=round(salary_score * 100, 2),
                final_score=round(final_score * 100, 2)
            )
            
            # Add to scores list
            scores.append(applicant_score)
        
        # Return the response with all scores
        return GenerateScoreResponse(scores=scores)