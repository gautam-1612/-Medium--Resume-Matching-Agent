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
class Ticket(BaseModel) :
    name: str;
    email: str;
    Percentage_matched: str;
    skills: str;

schema = Ticket.model_json_schema();          # model_json_schema() converts Pydantic model into a JSON Schema.

response_format = {"type": "json_object"}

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
    "content" : f'''You are a resume Evaluator. This is a Job description {text} please give the skill match in percentage and provide the skill that matched along with personal information. Give me the information strictly based on this {schema} in JSON format.'''
}

# crafting a user message
prompt = f"""
    Resume — Ananya Sharma

Ananya Sharma
Jaipur, India
ananya.sharma.hm@example.com | +91-98765-67890

Professional Summary

Hospitality professional with 2 years of experience in hotel operations and guest services. Experienced in front-desk operations, guest relationship management, reservation handling, event coordination, and maintaining high standards of customer service. Strong communication and organizational skills with an interest in developing a career in hotel management and hospitality operations.

Professional Experience
Guest Relations Executive — Royal Heritage Hotel

July 2024 – Present | Jaipur, India

Handle daily guest check-ins and check-outs.
Assist guests with room reservations and booking modifications.
Resolve guest complaints and coordinate with housekeeping and maintenance teams.
Maintain guest records and ensure accurate reservation information.
Coordinate special requests for business and leisure travelers.
Prepare daily occupancy and guest-service reports.
Communicate with guests through email and telephone.
Assist management with customer satisfaction initiatives.
Coordinate with restaurant and housekeeping departments to ensure smooth guest experiences.
Front Office Associate — The Grand Palace Hotel

June 2023 – June 2024 | Jaipur, India

Managed front-desk operations and guest inquiries.
Processed hotel reservations and cancellations.
Assisted guests with check-in and check-out procedures.
Maintained daily occupancy records.
Handled cash and card payments.
Coordinated airport transfers and local transportation for guests.
Assisted in organizing small corporate events and meetings.
Maintained professional communication with guests and hotel staff.
Education

Bachelor of Hotel Management
Rajasthan Institute of Hospitality Management, Jaipur
2023

Skills
Guest Relationship Management
Hotel Operations
Front Desk Management
Reservation Management
Event Coordination
Customer Service
Complaint Resolution
Communication Skills
Microsoft Office
Excel
Teamwork
Time Management
Organizational Skills
Certifications
Certificate in Hospitality Operations
Customer Service Excellence Training
Food Safety Awareness Certification
"""

role = "user";
message = {
    "role" : role,
    "content" : prompt,
}

# message list
messages = [systemMessage, message];

response = client.chat.completions.create(model=model, messages=messages, response_format=response_format);
print(response);

print("\n\n","*"*40, "\n\n");

answer = response.choices[0].message.content;
print(answer);
