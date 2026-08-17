"""
AI HR Assistant Chatbot
Answers candidate FAQs using Azure OpenAI GPT-4o
"""
from openai import AzureOpenAI

# ============================================
# YOUR AZURE CREDENTIALS (Already configured!)
# ============================================
AZURE_OPENAI_ENDPOINT = "https://hr-hiring-openai.openai.azure.com/"
AZURE_OPENAI_KEY = "YOUR- AZURE-OPENAI-KEY"
AZURE_OPENAI_DEPLOYMENT = "gpt-4o-hr"

print("📡 Connecting to Azure OpenAI...")

client = AzureOpenAI(
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_key=AZURE_OPENAI_KEY,
    api_version="2024-08-01-preview"
)

def hr_chatbot(user_question, conversation_history=None):
    """HR chatbot that answers candidate FAQs"""
    
    # Initialize history if none is provided
    if conversation_history is None:
        conversation_history = []
        
    system_prompt = """You are an HR assistant for our company. Answer questions about:
    - Job application process and timeline
    - Interview stages and what to expect
    - Company culture and benefits
    - Salary ranges (be general, mention market-competitive)
    - Next steps after application
    
    Be friendly, professional, and concise. If you don't know the answer, politely offer to connect them with a human recruiter."""
    
    # Build the message sequence
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(conversation_history)
    messages.append({"role": "user", "content": user_question})
    
    try:
        response = client.chat.completions.create(
            model=AZURE_OPENAI_DEPLOYMENT,
            messages=messages,
            temperature=0.7,  # slightly creative but professional
            max_tokens=300
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ Error connecting to AI: {str(e)}"

# ============================================
# RUN THE TEST
# ============================================
if __name__ == "__main__":
    print("\n" + "="*70)
    print("💬 HR CHATBOT TERMINAL TEST")
    print("="*70)
    
    # Test Question 1
    q1 = "What is the interview process for software engineers?"
    print(f"\n🧑 Candidate: {q1}")
    print(f"🤖 HR Bot: {hr_chatbot(q1)}")
    
    # Test Question 2
    q2 = "How long does the hiring process typically take?"
    print(f"\n🧑 Candidate: {q2}")
    print(f"🤖 HR Bot: {hr_chatbot(q2)}")
    
    print("\n" + "="*70)