from sentence_transformers import SentenceTransformer
from services.scoring_service import ScoringService

def get_scoring_service():
    model = SentenceTransformer("all-MiniLM-L6-v2")
    return ScoringService(model)
