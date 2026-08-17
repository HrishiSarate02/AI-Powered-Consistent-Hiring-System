"""
AI-Powered Resume Screening Engine
Analyzes resumes against job descriptions using Azure OpenAI GPT-4o
"""

import os
from openai import AzureOpenAI
from azure.storage.blob import BlobServiceClient
import json
from datetime import datetime

# ============================================
# YOUR AZURE CREDENTIALS (Already configured!)
# ============================================

AZURE_OPENAI_ENDPOINT = "https://hr-hiring-openai.openai.azure.com/"
AZURE_OPENAI_KEY = "YOUR-SECRET-AZURE-OPENAI KEY"
AZURE_OPENAI_DEPLOYMENT = "gpt-4o-hr"

STORAGE_CONNECTION_STRING = "DefaultEndpointsProtocol=https;AccountName=hrhiringstorage123;AccountKey=g3VXued/TItAja4GcHZAs0tvytEFBXo8qKUs9bC0aSJ9mwrxkckIBhuJhYNegznQ3OGTpZKNCaS1+ASt+PTNbQ==;EndpointSuffix=core.windows.net"
CONTAINER_NAME = "resumes"

# ============================================
# INITIALIZE AZURE CLIENTS
# ============================================

print("="*70)
print("🚀 AI-POWERED RESUME SCREENING ENGINE - Starting...")
print("="*70)
print()

print("📡 Step 1: Connecting to Azure OpenAI (GPT-4o)...")
try:
    openai_client = AzureOpenAI(
        azure_endpoint=AZURE_OPENAI_ENDPOINT,
        api_key=AZURE_OPENAI_KEY,
        api_version="2024-08-01-preview"
    )
    print("✅ Successfully connected to Azure OpenAI")
    print(f"   Model: {AZURE_OPENAI_DEPLOYMENT}")
except Exception as e:
    print(f"❌ Failed to connect to Azure OpenAI: {e}")
    exit(1)

print()
print("📦 Step 2: Connecting to Azure Storage...")
try:
    blob_service = BlobServiceClient.from_connection_string(STORAGE_CONNECTION_STRING)
    container_client = blob_service.get_container_client(CONTAINER_NAME)
    print("✅ Successfully connected to Azure Storage")
    print(f"   Container: {CONTAINER_NAME}")
except Exception as e:
    print(f"❌ Failed to connect to Azure Storage: {e}")
    exit(1)

print()
print("="*70)
print()

# ============================================
# CORE FUNCTIONS
# ============================================

def download_resume_from_storage(blob_name):
    """
    Download resume text from Azure Blob Storage
    
    Args:
        blob_name: Name of the resume file (e.g., "john_doe_resume.txt")
    
    Returns:
        str: Resume text content
    """
    try:
        print(f"   📄 Downloading: {blob_name}")
        blob_client = container_client.get_blob_client(blob_name)
        
        # Download the file as bytes
        resume_bytes = blob_client.download_blob().readall()
        
        # Convert bytes to text (assuming UTF-8 encoding)
        resume_text = resume_bytes.decode('utf-8')
        
        print(f"   ✅ Downloaded {len(resume_text)} characters")
        return resume_text
        
    except Exception as e:
        print(f"   ❌ Error downloading {blob_name}: {e}")
        return None


def analyze_resume_with_gpt4(resume_text, job_description):
    """
    Use GPT-4o to analyze resume against job requirements
    
    Args:
        resume_text: Full text of the candidate's resume
        job_description: Full job posting description
    
    Returns:
        dict: Structured evaluation with score, strengths, gaps, recommendation
    """
    print(f"   🤖 Analyzing with GPT-4o...")
    
    # Create the prompt for GPT-4
    analysis_prompt = f"""You are an expert technical recruiter with 15 years of experience evaluating software engineering candidates.

Your task: Analyze this candidate's resume against the job requirements and provide a comprehensive evaluation.

**JOB DESCRIPTION:**
{job_description}

**CANDIDATE'S RESUME:**
{resume_text}

Provide your evaluation in this EXACT JSON format (no additional text before or after):
{{
  "match_score": 85,
  "overall_fit": "Strong Fit",
  "top_strengths": [
    "Specific strength 1 with evidence from resume",
    "Specific strength 2 with evidence from resume",
    "Specific strength 3 with evidence from resume"
  ],
  "key_gaps": [
    "Specific gap 1",
    "Specific gap 2"
  ],
  "technical_assessment": "Detailed assessment of technical skills match",
  "experience_assessment": "Assessment of years and type of experience",
  "recommendation": "Detailed hiring recommendation with next steps",
  "hiring_decision": "STRONG_YES or YES or MAYBE or NO",
  "interview_focus_areas": [
    "Topic 1 to explore in interview",
    "Topic 2 to explore in interview"
  ]
}}

**SCORING GUIDELINES:**
- 90-100: Exceptional match, exceeds requirements
- 75-89: Strong match, meets all key requirements
- 60-74: Moderate match, meets most requirements
- 45-59: Weak match, significant gaps
- Below 45: Poor match, not qualified

Be thorough, specific, and unbiased in your evaluation."""

    try:
        # Call Azure OpenAI
        response = openai_client.chat.completions.create(
            model=AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert technical recruiter. Provide thorough, unbiased, data-driven candidate evaluations."
                },
                {
                    "role": "user",
                    "content": analysis_prompt
                }
            ],
            temperature=0.3,  # Lower temperature for more consistent, factual responses
            max_tokens=1500,
            response_format={"type": "json_object"}  # Ensures JSON output
        )
        
        # Extract the response
        gpt_response = response.choices[0].message.content
        
        # Parse JSON response
        evaluation = json.loads(gpt_response)
        
        print(f"   ✅ Analysis complete - Score: {evaluation['match_score']}/100")
        return evaluation
        
    except json.JSONDecodeError as e:
        print(f"   ❌ Error parsing GPT-4 response: {e}")
        print(f"   Raw response: {gpt_response[:200]}...")
        return None
    except Exception as e:
        print(f"   ❌ Error calling GPT-4: {e}")
        return None


def display_evaluation_report(candidate_name, evaluation, resume_file):
    """
    Pretty-print the evaluation results
    """
    print("\n" + "="*70)
    print(f"📊 CANDIDATE EVALUATION REPORT")
    print("="*70)
    print(f"Candidate: {candidate_name}")
    print(f"Resume File: {resume_file}")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    # Overall Score and Decision
    print(f"\n🎯 OVERALL ASSESSMENT")
    print(f"   Match Score: {evaluation['match_score']}/100")
    print(f"   Overall Fit: {evaluation['overall_fit']}")
    print(f"   Hiring Decision: {evaluation['hiring_decision']}")
    
    # Strengths
    print(f"\n💪 TOP STRENGTHS:")
    for i, strength in enumerate(evaluation['top_strengths'], 1):
        print(f"   {i}. {strength}")
    
    # Gaps
    print(f"\n⚠️  KEY GAPS:")
    for i, gap in enumerate(evaluation['key_gaps'], 1):
        print(f"   {i}. {gap}")
    
    # Technical Assessment
    print(f"\n🔧 TECHNICAL ASSESSMENT:")
    print(f"   {evaluation['technical_assessment']}")
    
    # Experience Assessment
    print(f"\n📅 EXPERIENCE ASSESSMENT:")
    print(f"   {evaluation['experience_assessment']}")
    
    # Interview Focus Areas
    print(f"\n💡 SUGGESTED INTERVIEW FOCUS AREAS:")
    for i, area in enumerate(evaluation.get('interview_focus_areas', []), 1):
        print(f"   {i}. {area}")
    
    # Recommendation
    print(f"\n📝 RECRUITER RECOMMENDATION:")
    print(f"   {evaluation['recommendation']}")
    
    print("\n" + "="*70 + "\n")


def generate_summary_report(all_evaluations):
    """
    Generate a summary ranking of all candidates
    """
    print("\n" + "="*70)
    print("📈 SCREENING SUMMARY - CANDIDATE RANKINGS")
    print("="*70)
    
    # Sort by score (highest first)
    sorted_evals = sorted(
        all_evaluations,
        key=lambda x: x['evaluation']['match_score'],
        reverse=True
    )
    
    print(f"\n{'Rank':<6} {'Candidate':<25} {'Score':<8} {'Decision':<15} {'Status'}")
    print("-" * 70)
    
    for rank, item in enumerate(sorted_evals, 1):
        eval_data = item['evaluation']
        candidate = item['candidate'][:24]  # Truncate if too long
        score = eval_data['match_score']
        decision = eval_data['hiring_decision']
        
        # Determine status emoji
        if score >= 75:
            status = "🟢 Move Forward"
        elif score >= 60:
            status = "🟡 Consider"
        else:
            status = "🔴 Pass"
        
        print(f"{rank:<6} {candidate:<25} {score:<8} {decision:<15} {status}")
    
    print("\n" + "="*70)
    
    # Statistics
    print("\n📊 SCREENING STATISTICS:")
    scores = [e['evaluation']['match_score'] for e in all_evaluations]
    print(f"   Total Candidates Screened: {len(all_evaluations)}")
    print(f"   Average Score: {sum(scores)/len(scores):.1f}")
    print(f"   Highest Score: {max(scores)}")
    print(f"   Lowest Score: {min(scores)}")
    
    strong_candidates = len([s for s in scores if s >= 75])
    print(f"   Strong Candidates (75+): {strong_candidates}")
    
    print("\n" + "="*70 + "\n")


# ============================================
# MAIN EXECUTION
# ============================================

def main():
    """
    Main function - screens all resumes and generates reports
    """
    
    # Define the job description
    job_description = """
**POSITION: Senior Java Developer**

**Location:** Remote / Hybrid
**Experience Required:** 5+ years in Java development

**REQUIRED SKILLS:**
- Strong expertise in Java programming (Java 8+, preferably Java 11/17)
- Advanced Spring Boot framework experience
- Microservices architecture design and implementation
- REST API development and best practices
- Cloud platforms: AWS or Azure (hands-on experience)
- Relational databases: PostgreSQL or MySQL
- Strong understanding of software design patterns
- Experience with Git version control

**PREFERRED SKILLS:**
- Apache Kafka or RabbitMQ for event-driven architecture
- Docker containerization
- Kubernetes orchestration
- CI/CD pipeline implementation (Jenkins, GitLab CI, GitHub Actions)
- NoSQL databases (MongoDB, Redis)
- Message queuing systems
- Test-driven development (TDD)
- Agile/Scrum methodologies

**RESPONSIBILITIES:**
- Design and develop scalable microservices using Spring Boot
- Architect cloud-native applications on AWS/Azure
- Collaborate with cross-functional teams (Product, DevOps, QA)
- Mentor junior developers and conduct code reviews
- Participate in technical design discussions
- Optimize application performance and scalability
- Implement best practices for security and reliability
- Contribute to technical documentation

**QUALIFICATIONS:**
- Bachelor's degree in Computer Science or related field
- 5+ years of professional Java development experience
- Proven track record of delivering production systems
- Strong problem-solving and analytical skills
- Excellent communication and teamwork abilities

**NICE TO HAVE:**
- AWS or Azure certifications
- Experience with frontend technologies (React, Angular)
- Open-source contributions
- Experience in fintech, e-commerce, or SaaS domains
"""
    
    # List of resumes to screen
    resumes_to_screen = [
        "john_doe_resume.txt",
        "jane_smith_resume.txt"
    ]
    
    print(f"\n🎯 STARTING RESUME SCREENING SESSION")
    print(f"Position: Senior Java Developer")
    print(f"Candidates to Screen: {len(resumes_to_screen)}")
    print(f"\n" + "="*70 + "\n")
    
    # Store all evaluations
    all_evaluations = []
    
    # Process each resume
    for idx, resume_file in enumerate(resumes_to_screen, 1):
        print(f"📋 Processing Candidate {idx}/{len(resumes_to_screen)}")
        
        try:
            # Step 1: Download resume from Azure Storage
            resume_text = download_resume_from_storage(resume_file)
            
            if not resume_text:
                print(f"   ⚠️  Skipping {resume_file} - could not download")
                continue
            
            # Step 2: Analyze with GPT-4
            evaluation = analyze_resume_with_gpt4(resume_text, job_description)
            
            if not evaluation:
                print(f"   ⚠️  Skipping {resume_file} - analysis failed")
                continue
            
            # Step 3: Display detailed report
            candidate_name = resume_file.replace("_resume.txt", "").replace("_", " ").title()
            display_evaluation_report(candidate_name, evaluation, resume_file)
            
            # Store for summary
            all_evaluations.append({
                "candidate": candidate_name,
                "file": resume_file,
                "evaluation": evaluation
            })
            
        except Exception as e:
            print(f"   ❌ Unexpected error processing {resume_file}: {e}")
            continue
    
    # Generate summary report
    if all_evaluations:
        generate_summary_report(all_evaluations)
    else:
        print("⚠️  No candidates were successfully evaluated")
    
    print("✅ Resume screening session complete!")
    print(f"💰 Estimated cost: $0.05 - $0.10 USD (GPT-4 API calls)\n")


# Entry point
if __name__ == "__main__":
    main()