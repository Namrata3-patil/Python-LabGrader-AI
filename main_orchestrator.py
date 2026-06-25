# main_orchestrator.py
import os
from google import genai
from file_handler import load_and_scan_classroom_data
from api_connector import transmit_payload_to_gemini

def start_classroom_grading_pipeline():
    print("🤖 Starting LabGrader-AI Automation Pipeline...")
    
    # 1. Scan your directory and grab the rubric and student list
    rubric_text, student_files = load_and_scan_classroom_data()
    
    if not student_files:
        print("❌ Pipeline Stopped: No student submission files detected to grade.")
        return
        
    print(f"🚀 Found {len(student_files)} assignments. Beginning processing loop...\n")
    
    # This string will collect all individual results to feed into the final report
    all_compiled_results = ""
    
    # 2. Loop through every single student file found dynamically
    for current_file in student_files:
        clean_student_name = current_file.replace("student_", "").replace(".py", "").capitalize()
        file_path = os.path.join("submissions", current_file)
        
        with open(file_path, "r", encoding="utf-8") as f:
            raw_student_code = f.read()
            
        print(f"📝 Transmitting grading payload for: [ {clean_student_name} ]...")
        
        # Fire the data to your working Gemini API connector
        graded_report = transmit_payload_to_gemini(clean_student_name, raw_student_code, rubric_text)
        
        # Save the generated evaluation into a permanent markdown report file
        report_output_name = f"Evaluation_Report_{clean_student_name}.md"
        with open(report_output_name, "w", encoding="utf-8") as out_file:
            out_file.write(graded_report)
            
        print(f"✅ Safe! Saved report to disk: {report_output_name}\n")
        
        # Append this individual result to our running master log string
        all_compiled_results += f"\n--- EVALUATION FOR {clean_student_name} ---\n{graded_report}\n"
        
    # 3. ADVANCED AGENT TASK: Generate the Master Class Progress Report
    print("📊 Compiling comprehensive Class Progress Report dashboard...")
    
    analytics_prompt = f"""
    You are an Academic Progress Analyst. Review the following compiled student evaluation logs for this assignment:
    
    {all_compiled_results}
    
    Please generate a master markdown document titled '# Master Class Progress Report'. It must include:
    1. A clear Markdown Data Table listing each student's name and their final score out of 100.
    2. The calculated class average score.
    3. 'Common Class Mistakes' section: Identify what conceptual coding bugs or syntax errors multiple students repeated.
    4. 'At-Risk Action List' section: Explicitly list any students who scored low or need urgent 1-on-1 human tutoring help.
    """
    
    # Send the combined analytical prompt to Gemini
    try:
        client = genai.Client()
        analytics_response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=analytics_prompt
        )
        
        # Save the master dashboard file
        with open("Class_Progress_Report.md", "w", encoding="utf-8") as report_file:
            report_file.write(analytics_response.text)
            
        print("📈 Success! Master file generated: Class_Progress_Report.md")
        
    except Exception as e:
        print(f"❌ Error compiling analytics report: {e}")
        
    print("\n✨ All individual records and classroom dashboards are complete!")

if __name__ == "__main__":
    start_classroom_grading_pipeline()