# AI Resume Matcher

An AI-powered resume screening and job-matching system that extracts structured information from Job Descriptions (JDs) and resumes, compares candidates against the role, calculates deterministic match scores, and ranks candidates.

## Overview

The project combines **LLM-based information extraction and semantic matching** with **Python-based deterministic scoring**.

Instead of asking an LLM to directly assign a final resume score, the system uses the LLM to identify evidence:

- Required skills matched/missing
- Preferred skills matched/missing
- Education compatibility
- Experience compatibility

Python then calculates the final score using configurable category weights.

This separation makes the scoring process more transparent and controllable.

## Features

- Extract structured Job Description information using an LLM
- Parse resumes from:
  - PDF
  - DOCX
- Extract candidate:
  - Name
  - Email
  - Phone
  - Skills
  - Experience
  - Education
  - Projects
  - Certifications
- Structured validation with **Pydantic**
- Compare resumes against required and preferred JD skills
- Evaluate education and professional experience
- Deterministic weighted scoring in Python
- Rank candidates from highest to lowest score
- Generate concise explanations for each candidate

## Tech Stack

- **Python**
- **Groq API**
- **Pydantic**
- **PyPDF**
- **python-docx**
- **python-dotenv**

## Architecture

```text
                     Job Description
                            |
                            v
                   +----------------+
                   |   LLM Parser   |
                   +----------------+
                            |
                            v
                   +----------------+
                   | Pydantic JD    |
                   | Schema         |
                   +----------------+
                            |
                            |
Resume Files                |
(PDF / DOCX)                |
      |                     |
      v                     |
+-------------+             |
| Text Parser |             |
+-------------+             |
      |                     |
      v                     |
+----------------+          |
|   LLM Parser   |          |
+----------------+          |
      |                     |
      v                     |
+----------------+          |
| Pydantic       |          |
| Resume Schema  |          |
+----------------+          |
      |                     |
      +----------+----------+
                 |
                 v
        +-------------------+
        | Resume Matcher    |
        |                   |
        | Required Skills   |
        | Preferred Skills  |
        | Education         |
        | Experience        |
        +-------------------+
                 |
                 v
        +-------------------+
        | Python Scoring    |
        +-------------------+
                 |
                 v
        +-------------------+
        | Candidate Ranking |
        +-------------------+
```

## Matching Pipeline

### 1. Job Description Extraction

The Job Description is sent to the LLM and converted into a structured schema containing information such as:

```text
Role
Required Skills
Preferred Skills
Education Requirements
Minimum Experience
Responsibilities
```

### 2. Resume Extraction

Each resume is converted into text and passed to the LLM.

The extracted information is validated using a Pydantic model.

Example:

```python
class Resume(BaseModel):
    name: str
    email: str
    phone: str
    skills: list[str]
    experiences: list[Experience]
    total_experience_years: str
```

### 3. Resume Matching

The LLM compares each resume with the structured Job Description.

It returns:

```text
Required matched skills
Required missing skills

Preferred matched skills
Preferred missing skills

Education match
Experience match

Details
```

The LLM is instructed to use only information explicitly present in the resume and Job Description.

### 4. Deterministic Scoring

Python calculates the scores instead of allowing the LLM to directly determine the final percentage.

#### Required Skills

```text
matched / (matched + missing) × 100
```

#### Preferred Skills

```text
matched / (matched + missing) × 100
```

#### Education

The current mapping is:

| Match | Score |
|---|---:|
| Direct match | 100 |
| Related match | 70 |
| Partial match | 40 |
| No match | 0 |

#### Experience

The current mapping is:

| Match | Score |
|---|---:|
| Strong match | 100 |
| Good match | 75 |
| Partial match | 50 |
| Weak match | 25 |
| No match | 0 |

### 5. Overall Score

Current weights:

```text
Required Skills   → 60%
Preferred Skills  → 10%
Education         → 15%
Experience        → 15%
```

Formula:

```text
Overall Score =
    Required Score × 0.60
  + Preferred Score × 0.10
  + Education Score × 0.15
  + Experience Score × 0.15
```

Candidates are then sorted by the calculated score.

## Example

A candidate may receive:

```text
Required Skills   → 75%
Preferred Skills  → 27.27%
Education         → 100%
Experience        → 50%
```

The final score becomes:

```text
75 × 0.60
+ 27.27 × 0.10
+ 100 × 0.15
+ 50 × 0.15

= 70.23%
```

The candidate can then be ranked against the other resumes.

## Project Structure

```text
AI-Resume-Matcher/
│
├── main.py
├── README.md
├── pyproject.toml
├── .env
│
└── resumes/
    ├── resume1.pdf
    ├── resume2.docx
    └── ...
```

> Keep `.env` out of version control. Never commit API keys.

## Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd <your-repository-name>
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

If using the project's configured dependency file:

```bash
pip install -e .
```

Or install the required packages manually:

```bash
pip install groq pydantic pypdf python-docx python-dotenv
```

### 4. Configure the API key

Create a `.env` file:

```env
GROQ_API_KEY=your_api_key_here
```

The application loads the key using:

```python
load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")
```

### 5. Add resumes

Place PDF and DOCX resumes inside:

```text
resumes/
```

### 6. Run

```bash
python main.py
```

## Example Output

```text
**************************************************

Name: Ashish Raj
Email: ashishraj2315@gmail.com
Score: 70.23%
Details: Ashish shows strong required competencies with Python/C++
proficiency and solid data-structures/algorithms knowledge...

--------------------------------------------------

Name: Anshit Verma
Email: None
Score: 33.64%
Details: The candidate shows strong language proficiency in Python
and C++ but has significant gaps in the required skills...

--------------------------------------------------
```

## Why This Approach?

A simple implementation could ask an LLM:

```text
"Give this resume a match score from 0 to 100."
```

However, this makes the scoring difficult to control and reproduce.

This project instead follows:

```text
LLM
 ↓
Extract evidence
 ↓
Structured output
 ↓
Python scoring
 ↓
Candidate ranking
```

The LLM handles semantic understanding, while Python handles the business logic and numerical calculation.

## Current Limitations

The current version is a V1 matching engine and has several areas that can be improved:

- Skill normalization is not yet implemented
- Similar skill names may be treated differently
  - `ReactJS`
  - `React.js`
  - `React JS`
- All required skills currently contribute equally
- All preferred skills currently contribute equally
- Matching depends on the quality of the LLM's extraction
- No frontend/UI yet
- No persistent database
- No retry/error-handling layer for failed API calls
- No batch-processing optimization
- Resume parsing currently focuses on PDF and DOCX text

## Future Improvements

### Skill Normalization

Map equivalent terms to a canonical skill:

```text
ReactJS
React.js
React JS
        ↓
      React
```

### Skill Importance

Introduce different importance levels:

```text
Critical
Important
Nice-to-have
```

or assign individual skill weights.

### Evidence-Based Matching

Return evidence for every matched skill:

```json
{
  "skill": "AWS",
  "matched": true,
  "evidence": "Built a CI/CD pipeline using AWS"
}
```

This would make the matching system more explainable.

### Web Application

Build a frontend where recruiters can:

- Upload resumes
- Enter/upload a Job Description
- View candidate rankings
- Inspect matched skills
- Inspect missing skills
- View category scores
- Compare candidates

### Backend API

Expose the matching engine through FastAPI:

```text
Frontend
   ↓
FastAPI
   ↓
Resume/JD Processing
   ↓
LLM
   ↓
Matching Engine
   ↓
Database
```

## Key Learning Outcomes

This project demonstrates practical experience with:

- LLM API integration
- Prompt engineering
- Structured LLM outputs
- Pydantic data validation
- PDF/DOCX processing
- Resume information extraction
- Job Description parsing
- Semantic matching
- Deterministic scoring
- Weighted ranking
- Python data processing

## Disclaimer

This project is intended as a technical demonstration and should not be used as the sole basis for real-world hiring decisions. Automated resume matching can miss context, transferable skills, and information that is not explicitly present in a resume.
