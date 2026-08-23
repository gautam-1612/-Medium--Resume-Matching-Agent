import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key kaha hai ?")

client = Groq(api_key=my_api_key)

model = "openai/gpt-oss-120b"

# building schema with pydantic
from pydantic import BaseModel

# -------------------------------------------------
# step 1 - schema and system message for Job Description


job_description = """
Description
Do you want to solve real customer problems through innovative technology? Do you enjoy working on scalable services in a collaborative team environment? Do you want to see your code directly impact millions of customers worldwide?

At Amazon, we hire the best minds in technology to innovate and build on behalf of our customers. Customer obsession is part of our company DNA, which has made us one of the world's most beloved brands.

Our Software Development Engineers (SDEs) use modern technology to solve complex problems while seeing their work's impact first-hand. The challenges SDEs solve at Amazon are meaningful and influence millions of customers, sellers, and products globally. We seek individuals passionate about creating new products, features, and services while managing ambiguity in an environment where development cycles are measured in weeks, not years.

At Amazon, we believe in ownership at every level. As an SDE-I, you'll own the entire lifecycle of your code - from design through deployment and ongoing operations. This ownership mindset, combined with our commitment to operational excellence, ensures we deliver the highest quality solutions for our customers.

We're looking for curious minds who think big and want to define tomorrow's technology. At Amazon, you'll grow into the high-impact engineer you know you can be, supported by a culture of learning and mentorship. Every day brings exciting new challenges and opportunities for personal growth.
Key job responsibilities
• Collaborate and communicate effectively with experienced cross-disciplinary Amazonians to design, build, and operate innovative products and services that delight our customers, while participating in technical discussions to drive solutions forward.
• Design and develop scalable solutions using cloud-native architectures and microservices in a large distributed computing environment.
• Participate in code reviews and contribute to technical documentation.
• Build and maintain resilient distributed systems that are scalable, fault-tolerant, and cost-effective.
• Leverage and contribute to the development of GenAI and AI-powered tools to enhance development productivity while staying current with emerging technologies.
• Write clean, maintainable code following best practices and design patterns.
• Work in an agile environment practicing CI/CD principles while participating in operational responsibilities including on-call duties.
• Demonstrate operational excellence through monitoring, troubleshooting, and resolving production issues.
Basic Qualifications
- Experience with at least one general-purpose programming language such as Java, Python, C++, C#, Go, Rust, or TypeScript
- Experience with data structure implementation, basic algorithm development, and/or object-oriented design principles
- Currently has, or is in the process of obtaining a bachelor’s degree in Computer Science, Computer Engineering, Data Science, Information Systems, or related STEM fields
- Must be 18 years of age of older
Preferred Qualifications
- Experience from previous technical internship(s) or demonstrated project experience
- Experience with one or more of the following: AI tools for development productivity, Cloud platforms (preferably AWS), Database systems (SQL and NoSQL), Contributing to open-source projects, Version control systems, Debugging and troubleshooting complex systems
- Demonstrated ability to learn and adapt to new technologies quickly
- Basic understanding of software development lifecycle (SDLC)
- Strong problem-solving and analytical skills
- Excellent written and verbal communication skills
"""


class JobD(BaseModel):
    role: str
    required_skills: list[str]
    preferred_skills: list[str]
    minimum_experience: float | None
    education_requirements: list[str]
    responsibilities: list[str]


jobd_schema = JobD.model_json_schema()

system_prompt = f"""
You are an expert HR assistant.

Your job is to analyze job descriptions and extract
structured information from them.

Return ONLY valid JSON matching this schema:

{jobd_schema}
IMPORTANT:
Do NOT return the schema itself.
Do NOT return fields like "properties", "title" or "type".
Fill the schema with actual information extracted from the job description.

If minimum experience is not mentioned, return null.
If information for a list is missing, return an empty list.
Do not invent information.
"""

user_prompt = f"""
        Analyze the following job description:

        {job_description}
    """

message_system = {"role": "system", "content": system_prompt}

message_user = {"role": "user", "content": user_prompt}

response_format = {"type": "json_object"}


messages = [message_system, message_user]

response = client.chat.completions.create(
    model=model, messages=messages, response_format=response_format
)

answer = response.choices[0].message.content

raw_json = answer
print(raw_json)

import json

job_data = json.loads(raw_json)

job = JobD(**job_data)  # ** means unpack a dictionary into keyword arguments.

print(job.minimum_experience)
print(job.education_requirements)

# ----------------------------------------------------
# step 2 - Making schema for Experiences and Resume and
#          preparing values to be filled in the schema.


class Experience(BaseModel):
    Company: str | None = None
    Role: str | None = None
    Duration: str | None = None
    Skills: list[str] = []
    Description: str | None = None


experience_Schema = Experience.model_json_schema()


class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None

    total_experience_years: float | None = None

    skills: list[str] = []
    experiences: list[Experience] = []
    education: list[str] = []
    projects: list[str] = []
    certifications: list[str] = []


resume_Schema = Resume.model_json_schema()

# resume parsing
from pathlib import Path
from pypdf import PdfReader
from docx import Document
import time


def extract_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text


def extract_docx(file):
    doc = Document(file)
    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"
    return text


# defining path and filtering files
# also making LLM call for resume data extraction.

path = Path("./resumes")
list_Of_Resume = []

for file in path.iterdir():
    text = ""
    if file.suffix == ".pdf":
        text = extract_pdf(file)
    elif file.suffix == ".docx":
        text = extract_docx(file)
    else:
        print("/n" * 3, "!" * 20, "Format not supported.")

    systemMessage = {
        "role": "system",
        "content": f"""
            You are a Resume Information Extractor.

Your task is to extract structured information ONLY from the provided resume.

Resume:
{text}

Extract the information according to this schema:
{resume_Schema}

Rules:

1. Use ONLY information explicitly stated in the resume.
2. Do NOT add, infer, assume, or recommend anything that is not mentioned in the resume.
3. Extract the candidate's full name, email address, phone number, skills,
   professional experience, and total experience where available.
4. Skills should contain skills, technologies, programming languages, frameworks,
   databases, tools, platforms, and other technical/professional skills explicitly
   mentioned in the resume.
5. For each experience entry, extract:
   - Company: the company or organization name.
   - Role: the candidate's job title or position.
   - Duration: the employment duration exactly as stated or summarized without
     changing its meaning.
   - Skills: skills or technologies explicitly associated with that experience.
   - Description: the responsibilities, work performed, contributions, or achievements
     explicitly mentioned for that experience.
6. Include internships, professional experience, work experience, and other relevant
   employment experience as Experience entries when they are explicitly mentioned.
7. Do NOT treat projects, education, or certifications as professional experience
   unless the resume explicitly presents them as work experience.
8. Calculate Total_Experience_In_Years only when the resume provides enough explicit
   information to determine it reliably. Otherwise, use an appropriate empty value.
9. If a field is not mentioned, return an appropriate empty value according to the schema.
10. Preserve the meaning of the resume. Do not exaggerate, summarize away important
    information, or add skills based on assumptions.
11. Return ONLY valid JSON matching the provided schema.
12. Do not include explanations, markdown, comments, or additional fields.

""",
    }

    messages = [systemMessage]

    time.sleep(8)
    response = client.chat.completions.create(
        model=model, messages=messages, response_format=response_format
    )

    print("\n\n", "*" * 40, "\n\n")

    resume_Response = response.choices[0].message.content
    print(resume_Response)
    list_Of_Resume.append(resume_Response)
    time.sleep(8)


# ----------------------------------------------------
# step 3 - Comparing resumes and JD
#


class FinalCheck(BaseModel):
    Name: str
    email: str | None = None

    Required_matched_skills: list[str]
    Required_missing_skills: list[str]

    Preferred_matched_skills: list[str]
    Preferred_missing_skills: list[str]

    Education_match: str
    Experience_match: str

    Details: str


finalCheck_schema = FinalCheck.model_json_schema()

systemMessage = {
    "role": "system",
    "content": f"""
You are a Resume Matcher.

Your task is to compare the provided resume with the given Job Description.

Job Description:
{job}

Return ONLY valid JSON matching this schema:
{finalCheck_schema}

### Required Skills

Compare the candidate's resume against every required skill in the Job Description.

Return:
- Required_matched_skills: skills explicitly supported by the resume.
- Required_missing_skills: required skills for which there is no explicit evidence in the resume.

Do not give a percentage score.

### Preferred Skills

Compare the candidate's resume against every preferred skill.

Return:
- Preferred_matched_skills: preferred skills explicitly supported by the resume.
- Preferred_missing_skills: preferred skills for which there is no explicit evidence.

Do not give a percentage score.

### Education

Compare the candidate's education with the Job Description.

Education_match must be exactly one of:

- "direct_match"
- "related_match"
- "partial_match"
- "no_match"

Use "direct_match" when the degree and field directly satisfy the requirement.

Use "related_match" when the degree is in a related field.

Use "partial_match" when only part of the educational requirement is satisfied.

Use "no_match" when there is no relevant educational qualification.

### Experience

Compare the candidate's professional experience with the Job Description.

Experience_match must be exactly one of:

- "strong_match"
- "good_match"
- "partial_match"
- "weak_match"
- "no_match"

Consider only explicitly stated professional experience.

Do not treat projects as professional experience.

Internships may be considered when explicitly listed as internships/work experience.

### Important Rules

1. Use ONLY information explicitly present in the resume and Job Description.
2. Do not invent skills, experience, education, or qualifications.
3. Do not assume that a related technology means the candidate knows the required technology.
4. Keep Required Skills and Preferred Skills completely separate.
5. Check every required and preferred skill.
6. Do not calculate or return percentage scores.
7. Details should be a concise 2–3 sentence explanation of the strongest matches and most important gaps.
8. Return ONLY the JSON object.
9. Do not return markdown or ```json.
10. Do not add fields outside the provided schema.
""",
}

# candidate list
candidate_List = []

for resume in list_Of_Resume:
    message = {
        "role": "user",
        "content": resume,
    }

    messages = [systemMessage, message]

    time.sleep(8)
    response = client.chat.completions.create(
        model=model, messages=messages, response_format=response_format
    )

    print("\n\n", "*" * 40, "\n\n")

    final_response_raw = response.choices[0].message.content
    final_response = json.loads(final_response_raw)
    final_response = FinalCheck(**final_response)

    required_total = len(final_response.Required_matched_skills) + len(
        final_response.Required_missing_skills
    )

    if required_total > 0:
        required_score = (
            len(final_response.Required_matched_skills) / required_total
        ) * 100
    else:
        required_score = 0

    # Preferred Skills Score
    preferred_total = len(final_response.Preferred_matched_skills) + len(
        final_response.Preferred_missing_skills
    )

    if preferred_total > 0:
        preferred_score = (
            len(final_response.Preferred_matched_skills) / preferred_total
        ) * 100
    else:
        preferred_score = 0

    # Education Score
    education_score_map = {
        "direct_match": 100,
        "related_match": 70,
        "partial_match": 40,
        "no_match": 0,
    }

    education_score = education_score_map.get(final_response.Education_match, 0)

    # Experience Score
    experience_score_map = {
        "strong_match": 100,
        "good_match": 75,
        "partial_match": 50,
        "weak_match": 25,
        "no_match": 0,
    }

    experience_score = experience_score_map.get(final_response.Experience_match, 0)

    # -----------------------------------------
    # YOUR WEIGHTAGE

    required_weight = 0.60
    preferred_weight = 0.10
    education_weight = 0.15
    experience_weight = 0.15

    # -----------------------------------------
    # FINAL SCORE

    overall_score = (
        required_score * required_weight
        + preferred_score * preferred_weight
        + education_score * education_weight
        + experience_score * experience_weight
    )

    candidate_Data = {}

    print(final_response)

    candidate_Data["Name"] = final_response.Name
    candidate_Data["Email"] = final_response.email
    candidate_Data["Detail"] = final_response.Details
    candidate_Data["score"] = round(overall_score, 2)

    candidate_List.append(candidate_Data)

# Sorting list
# top 2

candidate_List.sort(key=lambda x: x["score"], reverse=True)

for candidate in candidate_List:
    print("----------")
    print(candidate)
