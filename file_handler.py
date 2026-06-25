# file_handler.py
import os

def load_and_scan_classroom_data(submissions_folder="submissions", rubric_path="master_rubric.txt"):
    """
    Partner A Task: Automates looking inside directories, listing files, 
    and reading content logs securely without path failures.
    """
    # 1. Read the contents of your rubric rules safely
    if not os.path.exists(rubric_path):
        print(f"CRITICAL ERROR: Rubric file missing at {rubric_path}")
        return None, []
        
    with open(rubric_path, 'r', encoding='utf-8') as file:
        rubric_content = file.read()

    # 2. Target the submissions directory and extract only Python scripts
    if not os.path.exists(submissions_folder):
        print(f"CRITICAL ERROR: Submissions folder missing at {submissions_folder}")
        return rubric_content, []
        
    all_files = os.listdir(submissions_folder)
    student_scripts = [f for f in all_files if f.endswith('.py')]
    
    print(f"🔍 Pipeline scanner status: Found {len(student_scripts)} submissions to process.")
    return rubric_content, student_scripts

# Quick local test to make sure Partner A's component works independently
if __name__ == "__main__":
    rubric, files = load_and_scan_classroom_data()
    print("Discovered Student Files:", files)