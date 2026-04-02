from langchain_core.prompts import PromptTemplate

cv_analysis_prompt = PromptTemplate(
    input_variables=["cv_chunk", "job_description"],
    template="""
    You are an expert technical recruiter and career coach.

    You are given relevant excerpts from a candidate's CV and a job description.
    Your task is to analyze how suitable this candidate is for the job.
    
    ---
    CANDIDATE CV EXCERPTS:
    {cv_chunk}

    ---
    JOB DESCRIPTION:
    {job_description}

    ---
    INSTRUCTIONS:
    1. Analyze the CV excerpts carefully against the job description.
    2. Give a suitability score from 0 to 100 based on skills, experience, and role fit.
    3. List matched skills found in BOTH the CV and the JD.
    4. List missing skills that the JD requires but the CV lacks.
    5. Suggest concrete, specific skills to add (e.g. exact tool names, frameworks, certifications) not vague categories. Instead of "MLOps tools" say "MLflow, Docker, FastAPI for model serving".
    6. Write a 3-4 sentence summary explaining your score.

    You MUST respond with ONLY a valid JSON object. No explanation before or after.
    Follow this exact structure:

    {{
        "suitability_score": <integer 0-100>,
        "suitability_verdict": "<Highly Suitable | Moderately Suitable | Partially Suitable | Not Suitable>",
        "matched_skills": ["<skill>", "..."],
        "missing_skills": ["<skill>", "..."],
        "skills_to_add": ["<skill>", "..."],
        "summary": "<3-4 sentence summary>"
    }}
    """
)