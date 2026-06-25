# setup_workspace.py
import os

def build_classroom_environment():
    print("🚀 Initiating local pipeline environment setup...")
    
    # 1. Create the submission inbox directory dynamically
    os.makedirs("submissions", exist_ok=True)
    print("📂 Created folder: /submissions")
    
    # 2. Generate a baseline master rubric answer key file
    with open("master_rubric.txt", "w", encoding="utf-8") as f:
        f.write(
            "ASSIGNMENT TASK:\n"
            "Write a Python function named 'is_even(x)' that returns True if a number is even, and False if it is odd.\n\n"
            "GRADING CRITERIA (100 Points):\n"
            "- 40 Points: Correct function name definition syntax.\n"
            "- 40 Points: Correct logic calculation checking if remainder is 0 (x % 2 == 0).\n"
            "- 20 Points: Includes descriptive variables or code comments.\n\n"
            "PENALTIES:\n"
            "- Deduct 20 points if the function uses a 'print()' statement inside instead of 'return'."
        )
    print("📄 Generated file: master_rubric.txt")
        
    # 3. Create dummy student submission files to test your architecture
    # Student 1: Flawless Submission
    with open("submissions/student_amit.py", "w", encoding="utf-8") as f:
        f.write(
            "def is_even(x):\n"
            "    # This checks if the division remainder is completely zero\n"
            "    if x % 2 == 0:\n"
            "        return True\n"
            "    else:\n"
            "        return False"
        )
        
    # Student 2: Minor Logic/Behavior bug (Prints instead of Returns)
    with open("submissions/student_sneha.py", "w", encoding="utf-8") as f:
        f.write(
            "def is_even(x):\n"
            "    # I am printing the answer on the screen\n"
            "    print(x % 2 == 0)"
        )

    print("\n✅ Verification workspace setup successfully complete! You are ready to build the logic.")

if __name__ == "__main__":
    build_classroom_environment()