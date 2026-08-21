import os;
from pathlib import Path;
from dotenv import load_dotenv
from groq import Groq;

load_dotenv();

my_api_key = os.getenv("GROQ_API_KEY");

if not my_api_key:
    raise ValueError('API key kaha hai ?');

client = Groq(api_key = my_api_key);

model = "openai/gpt-oss-120b";

# building schema with pydantic
from pydantic import BaseModel;

# -------------------------------------------------
# step 1 - schema and system message for Job Description

class JD(BaseModel) :
    Role: str;
    Required_Skills: list[str];
    Preferred_Skills: list[str];
    Educational_Requirements: str;
    Minimum_Experience: str;

jd_Schema = JD.model_json_schema();          # model_json_schema() converts Pydantic model into a JSON Schema.

# crafting system message
text = '''Job Title: Full Stack Software Engineer
Experience: 1–3 years
Location: Bengaluru, India
Employment Type: Full-time

About the Role

We are looking for a motivated Full Stack Software Engineer to join our engineering team. You will be responsible for designing, developing, testing, and maintaining scalable web applications. You will work closely with frontend, backend, product, and QA teams to build reliable and user-friendly products.

Responsibilities
Develop and maintain web applications using JavaScript/TypeScript.
Build responsive frontend applications using React.js.
Develop backend services and REST APIs using Node.js and Express.js.
Design and integrate RESTful APIs with frontend applications.
Work with both SQL and NoSQL databases.
Write clean, reusable, maintainable, and well-documented code.
Debug and troubleshoot application and production issues.
Write unit and integration tests for application components.
Participate in code reviews and follow software development best practices.
Use Git for source-code management and collaborate with other developers.
Work with CI/CD pipelines to automate application testing and deployment.
Containerize applications using Docker.
Collaborate with product managers, designers, and other engineers to deliver features.
Monitor application performance and improve scalability and reliability.
Required Skills

Frontend

Strong knowledge of JavaScript
Experience with React.js
HTML5 and CSS3
Understanding of responsive web design
Familiarity with state management such as Redux or Context API

Backend

Strong knowledge of Node.js
Experience with Express.js
REST API development
Authentication and authorization concepts
Understanding of asynchronous programming

Databases

Working knowledge of MongoDB
Working knowledge of SQL databases, preferably PostgreSQL or MySQL
Understanding of database design and indexing

Tools & DevOps

Git and GitHub/GitLab
Docker
Basic understanding of CI/CD
Familiarity with Linux environments

Software Engineering

Object-oriented programming and fundamental data structures
Debugging and problem-solving skills
Understanding of software development lifecycle
Experience writing automated tests
Preferred Skills
TypeScript
Next.js
AWS or another cloud platform
Redis
Microservices architecture
Kubernetes
Experience with GitHub Actions, Jenkins, or similar CI/CD tools
Familiarity with Agile/Scrum development
Education
Bachelor's degree in Computer Science, Software Engineering, Information Technology, or a related field.
Equivalent practical software development experience may also be considered.
What We Look For

The ideal candidate should demonstrate:

Strong problem-solving ability
Good understanding of software engineering fundamentals
Ability to work independently as well as in a team
Strong communication and collaboration skills
Ability to learn new technologies quickly
Attention to code quality, reliability, and maintainability'''
systemMessage = {
    "role": "system",
    "content": f"""
You are a Job Description information extractor.

Your task is to extract structured information ONLY from the provided Job Description.

Job Description:
{text}

Extract the information according to this schema:
{jd_Schema}

Rules:
1. Use ONLY information explicitly stated in the Job Description.
2. Do NOT add, infer, assume, or recommend anything that is not mentioned in the Job Description.
3. Required_Skills should contain skills, technologies, tools, programming languages,
   frameworks, platforms, or other technical/professional skills explicitly required.
4. Preferred_Skills should contain skills, technologies, tools, programming languages,
   frameworks, platforms, or other qualifications explicitly described as preferred,
   nice-to-have, desirable, or optional.
5. Keep Required_Skills and Preferred_Skills separate. Do not move a preferred skill
   into Required_Skills or vice versa.
6. Educational_Requirements should contain the stated degree, field of study,
   certification, or educational qualification.
7. Minimum_Experience should contain the minimum experience requirement exactly as
   stated or summarized without changing its meaning.
8. Role should contain the job title/position mentioned in the Job Description.
9. If a field is not mentioned, return an appropriate empty value according to the schema.
10. Return ONLY valid JSON matching the provided schema. Do not include explanations,
    markdown, or additional fields.
"""
}

messages = [systemMessage];

response_format = {"type": "json_object"}
response = client.chat.completions.create(model=model, messages=messages, response_format=response_format);

print("\n\n","*"*40, "\n\n");

answer = response.choices[0].message.content;
print(answer);


# ----------------------------------------------------
# step 2 - Making schema for Experiences and Resume and 
#          preparing values to be filled in the schema.

class Experience(BaseModel):
    Company: str;
    Role: str;
    Duration: str;
    Skills: list[str];
    Description: str;

experience_Schema = Experience.model_json_schema(); 

class Resume(BaseModel):
    name: str
    Email: str;
    phone: str;
    Skills: list[str];
    Experience: list[Experience];
    Total_Experience_In_Years: str;

resume_Schema = Resume.model_json_schema(); 

# resume parsing
from pathlib import Path;
from pypdf import PdfReader;
from docx import Document;
import time;

def extract_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text();
    return text;


def extract_docx(file):
    doc = Document(file)
    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"
    return text;

# defining path and filtering files 
# also making LLM call for resume data extraction.

path = Path('./resumes');
list_Of_Resume = [];

for file in path.iterdir():
    text = '';
    if file.suffix == '.pdf':
        text = extract_pdf(file);
    elif file.suffix == '.docx':
        text = extract_docx(file);
    else:
        print('/n'*3, '!'*20 ,"Format not supported.")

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

"""
    }

    messages = [systemMessage];

    response_format = {"type": "json_object"}
    time.sleep(8);
    response = client.chat.completions.create(model=model, messages=messages, response_format=response_format);

    print("\n\n","*"*40, "\n\n");

    answer = response.choices[0].message.content;
    print(answer);
    list_Of_Resume.append(answer);
    time.sleep(8);

