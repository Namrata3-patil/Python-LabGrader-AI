# api_connector.py
import os
from google import genai

def assemble_grading_instructions(student_name, student_code, master_rubric):
    prompt = f"""
You are an expert Computer Science Professor and Code Evaluator.

Evaluate the student's submission strictly according to the provided rubric.

MASTER RUBRIC:
{master_rubric}

STUDENT NAME:
{student_name}

STUDENT CODE:
{student_code}

Instructions:
1. Check if the code satisfies the rubric requirements.
2. Identify syntax errors if any.
3. Identify logic errors if any.
4. Mention strengths of the solution.
5. Mention mistakes and areas of improvement.
6. Provide constructive feedback.
7. Assign a final score out of 100.

Return the result in the following format:

# Evaluation Report

Student Name: {student_name}

Final Score: __/100

Syntax Status:
Pass / Warning / Fail

Logic Status:
Pass / Warning / Fail

Strengths:
- Point 1
- Point 2

Mistakes:
- Point 1
- Point 2

Feedback:
Provide detailed feedback.

Teacher Note:
Provide a short encouraging note.
"""
    return prompt

def transmit_payload_to_gemini(student_name, student_code, master_rubric):
    """
    Partner A Advanced Task: Securely connects to Google AI Studio, 
    authenticates using your local key, and runs the evaluation logic.
    """
    # 1. Fallback security check to ensure your terminal environment has the key loaded
    if not os.environ.get("GEMINI_API_KEY"):
        print("\n❌ PIPELINE CRITICAL ERROR: 'GEMINI_API_KEY' environment variable not detected.")
        print("👉 Please run this in your terminal before starting: set GEMINI_API_KEY=\"your_key\"")
        return None

    # 2. Initialize the official, secure Google GenAI Client connection
    client = genai.Client()

    # 3. Formulate the raw context window prompt (RAG Pattern)
    # This instructs Gemini to think dynamically, regardless of what file is uploaded!
    agent_instructions = f"""
    You are an automated Computer Science Laboratory Evaluator Agent. 
    Analyze the following student submission file dynamically based strictly on the Master Rubric key provided.
    
    ### TARGET STUDENT: 
    {student_name}
    
    ### MASTER RUBRIC KEY:
    {master_rubric}
    
    ### STUDENT CODE SUBMISSION:
    ```python
    {student_code}
    ```
    
    ### EVALUATION REQUIREMENTS:
    1. Give a definitive numerical score out of 100 based on the rubric criteria.
    2. Audit the code logic: highlight syntax bugs or behavior errors.
    3. Output your response as a clean, structured Markdown page.
    """

    # 4. Transmit to the lightning-fast Gemini 1.5 Flash engine
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=agent_instructions
        )
        return response.text
    except Exception as e:
        print(f"❌ Cloud transmission failure: {e}")
        return None

# Simple local debugging check to see if your system can talk to Google right now!
if __name__ == "__main__":
    print("Testing connection to Google AI Studio...")
    # Passing quick mock data to verify transmission
    sample_output = transmit_payload_to_gemini("TestUser", "print('Hello')", "Make sure it prints Hello")
    if sample_output:
        print("\n✅ Connection Flawless! Gemini responded:")
        print(sample_output)