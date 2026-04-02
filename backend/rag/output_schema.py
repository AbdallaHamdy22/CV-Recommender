from pydantic import BaseModel, Field

class CVAnalysisResult(BaseModel):
    """
    Structured output for CV vs Job Description analysis.
    Pydantic enforces types and Field descriptions guide the LLM
    on what to put in each field.
    """

    suitability_score: int = Field(
        description="A score from 0 to 100 indicating how suitable the CV is for the job.",
        ge=0,  # greater than or equal to 0
        le=100 # less than or equal to 100
    )

    suitability_verdict: str = Field(
        description="One of: 'Highly Suitable', 'Moderately Suitable', 'Partially Suitable', 'Not Suitable'"
    )
    
    matched_skills: list[str] = Field(
        description="Skills and experiences from the CV that directly match the job requirements."
    )

    missing_skills: list[str] = Field(
        description="Skills explicitly required in the job description that are absent from the CV."
    )

    skills_to_add: list[str] = Field(
        description="Concrete actionable skills the candidate should learn to become fully suitable."
    )

    summary: str = Field(
        description="3-4 sentence explanation of the score and overall fit assessment."
    )