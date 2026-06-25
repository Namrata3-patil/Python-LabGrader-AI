# app.py
import streamlit as st
import os
import glob
import time
import re
import random
from google import genai
from file_handler import load_and_scan_classroom_data

st.set_page_config(page_title="Python LabGrader AI", page_icon="🤖", layout="wide")

# ===================================================
# 📍 DEFINE ABSOLUTE DIRECTORY PATHS
# ===================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SUBMISSIONS_DIR = os.path.join(BASE_DIR, "submissions")

if not os.path.exists(SUBMISSIONS_DIR):
    os.makedirs(SUBMISSIONS_DIR)

# ===================================================
# 🧼 FRESH SYSTEM INITIALIZATION CLEANER
# ===================================================
def clear_all_workspace_data():
    stale_files = (
        glob.glob(os.path.join(BASE_DIR, "Evaluation_Report_*.html")) + 
        glob.glob(os.path.join(BASE_DIR, "Class_Progress_Report.html")) +
        glob.glob(os.path.join(SUBMISSIONS_DIR, "*.py"))
    )
    for f_path in stale_files:
        try: os.remove(f_path)
        except Exception: pass
    st.session_state["previous_upload_names"] = []

if "session_booted" not in st.session_state:
    st.session_state["session_booted"] = True
    clear_all_workspace_data()

# ===================================================
# 🔑 INFINITELY SCALABLE DYNAMIC LOAD BALANCER
# ===================================================
def get_all_active_keys():
    """Scans environmental memory and returns a list of all active tokens."""
    active_keys = []
    for key, value in os.environ.items():
        if key.startswith("GEMINI_API_KEY") and value.strip() != "":
            active_keys.append(value.strip())
    return active_keys

# ===================================================
# 🎨 EXECUTIVE ACADEMIC TRANSCRIPT TEMPLATE & PARSER
# ===================================================
def convert_to_styled_html(title, header_subtitle, markdown_text):
    lines = markdown_text.strip().split("\n")
    html_out = []
    in_table = False
    
    for line in lines:
        stripped = line.strip()
        
        if stripped.startswith("|") and stripped.endswith("|"):
            if re.match(r"^\|[\s:|=-]+\|$", stripped):
                continue
                
            cells = [c.strip() for c in stripped.split("|")[1:-1]]
            tag = "th" if not in_table else "td"
            row_html = "  <tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in cells) + f"</tr>"
            
            if not in_table:
                html_out.append("<table>\n <thead>")
                html_out.append(row_html)
                html_out.append(" </thead>\n <tbody>")
                in_table = True
            else:
                html_out.append(row_html)
            continue
        else:
            if in_table:
                html_out.append(" </tbody>\n</table>")
                in_table = False

        if stripped.startswith("### "):
            html_out.append(f"<h3>{stripped[4:]}</h3>")
        elif stripped.startswith("## "):
            html_out.append(f"<h2>{stripped[3:]}</h2>")
        elif stripped.startswith("# "):
            html_out.append(f"<h1>{stripped[2:]}</h1>")
        elif stripped == "---":
            html_out.append("<hr>")
        else:
            line_processed = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", line)
            html_out.append(f"{line_processed}<br>")
            
    if in_table:
        html_out.append(" </tbody>\n</table>")

    clean_content = "\n".join(html_out)
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>{title}</title>
        <style>
            body {{ font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; margin: 0; padding: 40px; color: #334155; background-color: #F8FAFC; line-height: 1.6; }}
            .container {{ max-width: 900px; margin: 0 auto; background: #FFFFFF; padding: 45px; border-radius: 8px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05); border: 1px solid #E2E8F0; border-top: 6px solid #1E293B; }}
            .header-panel {{ padding-bottom: 20px; border-bottom: 2px solid #E2E8F0; margin-bottom: 30px; }}
            h1 {{ color: #0F172A; margin: 0 0 5px 0; font-size: 24px; font-weight: 700; letter-spacing: -0.02em; }}
            .subtitle {{ color: #64748B; margin: 0; font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; }}
            h2 {{ color: #1E293B; font-size: 16px; font-weight: 700; margin-top: 28px; margin-bottom: 10px; border-bottom: 1px solid #F1F5F9; padding-bottom: 4px; }}
            h3 {{ color: #334155; font-size: 14px; font-weight: 600; margin-top: 18px; margin-bottom: 8px; }}
            strong {{ color: #0F172A; font-weight: 700; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 15px; margin-bottom: 25px; box-shadow: 0 1px 3px rgba(0,0,0,0.02); }}
            th, td {{ border: 1px solid #E2E8F0; padding: 12px 14px; text-align: left; font-size: 13px; line-height: 1.5; }}
            th {{ background-color: #F8FAFC; color: #0F172A; font-weight: 600; text-transform: uppercase; font-size: 11px; letter-spacing: 0.05em; }}
            tr:nth-child(even) {{ background-color: #FAFAFA; }}
            hr {{ border: 0; border-top: 1px solid #E2E8F0; margin: 25px 0; }}
            ul, li {{ margin-left: 5px; padding-left: 0px; color: #475569; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header-panel"><p class="subtitle">{header_subtitle}</p><h1>{title}</h1></div>
            {clean_content}
        </div>
    </body>
    </html>
    """

# ===================================================
# 🛡️ DEFENSIVE MUTATING RETRY SYSTEM (ELIMINATES 429 STALLS)
# ===================================================
def call_gemini_with_retry(prompt_text):
    """
    Intelligently runs prompts. If a key triggers a 429 quota block, it removes 
    it from the active pool instantly to ensure fast fallback execution.
    """
    available_keys = get_all_active_keys()
    
    while available_keys:
        selected_key = random.choice(available_keys)
        client = genai.Client(api_key=selected_key)
        
        try:
            # Note: You can switch model to 'gemini-1.5-flash' if you run out of 2.5 quota during local testing
            response = client.models.generate_content(model='gemini-2.5-flash', contents=prompt_text)
            return response.text
            
        except Exception as err:
            err_msg = str(err)
            
            # Catch rolling quota limits
            if "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg:
                available_keys.remove(selected_key)
                if available_keys:
                    st.warning("⚠️ Active key daily limit reached. Instantly rotating to a backup key lane...")
                    time.sleep(2.0)
                    continue
                else:
                    st.error("❌ Critical Quota Failure: All supplied API keys are currently exhausted for the day.")
                    raise Exception("All keys in the load-balancer pool have hit their rolling 24-hour limits.")
            
            # Catch transient server load overloads
            elif "503" in err_msg:
                st.warning("⚠️ Global server lane crowded. Pacing execution line for 10s...")
                time.sleep(10.0)
                continue
                
            raise err

def process_dynamic_grading(rubric_text):
    student_files = [f for f in os.listdir(SUBMISSIONS_DIR) if f.endswith('.py')]
    
    old_html_reports = glob.glob(os.path.join(BASE_DIR, "Evaluation_Report_*.html")) + glob.glob(os.path.join(BASE_DIR, "Class_Progress_Report.html"))
    for old_report in old_html_reports:
        try: os.remove(old_report)
        except Exception: pass

    batch_summary_logs = ""
    
    for index, filename in enumerate(student_files):
        clean_name = filename.replace("student_", "").replace(".py", "").capitalize()
        file_path = os.path.join(SUBMISSIONS_DIR, filename)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            student_code = f.read()

        prompt = f"""
        You are an expert Computer Science Professor and Code Evaluator.
        Evaluate the student's submission strictly according to the provided rubric.

        MASTER RUBRIC:
        {rubric_text}

        STUDENT NAME:
        {clean_name}

        STUDENT CODE:
        ```python
        {student_code}
        ```

        Return the result using standard formatting. 
        Only use double asterisks ** around direct core metrics headers or standalone scores (e.g. **Final Score:** 80/100). 
        Do not wrap normal narrative feedback sentences in asterisks.
        Include sections for: Final Score, Syntax Status, Logic Status, Strengths, Mistakes, and a Teacher Note.
        """
        
        if index > 0:
            time.sleep(6.0) # Buffer pacing gap between submissions
            
        raw_ai_text = call_gemini_with_retry(prompt)
        
        beautiful_html = convert_to_styled_html(
            title=f"Student Performance Record: {clean_name}", 
            header_subtitle="LabGrader-AI Official Academic Transcript", 
            markdown_text=raw_ai_text
        )
        
        target_output_path = os.path.join(BASE_DIR, f"Evaluation_Report_{clean_name}.html")
        with open(target_output_path, "w", encoding="utf-8") as out_f:
            out_f.write(beautiful_html)
            
        batch_summary_logs += f"\n\n--- COMPILATION: {clean_name} ---\n{raw_ai_text}"

    time.sleep(6.0)
    
    analytics_prompt = f"""
    You are an Academic Progress Analyst. Review these compiled grading logs:
    {batch_summary_logs}
    
    Generate a master classroom progress report summary. 
    CRITICAL MANDATE: Start your response immediately with a structured summary matrix markdown table listing the name and final marks of all students evaluated. For example:
    | Student Name | Final Score | Syntax Status | Logic Status |
    |---|---|---|---|
    | Name | Score | Status | Status |

    Format metrics using asterisks ** strictly around labels like **Total Students Graded:** or **Class Average Score:**.
    Include sections for: Student Scoreboard Table, Class Average Calculation, Common Pitfalls, and an At-Risk Student List.
    """
    
    raw_analytics_text = call_gemini_with_retry(analytics_prompt)
    beautiful_class_html = convert_to_styled_html(
        title="Master Class Progress Analytics Report", 
        header_subtitle="LabGrader-AI Collective Batch Summary", 
        markdown_text=raw_analytics_text
    )
    
    master_report_path = os.path.join(BASE_DIR, "Class_Progress_Report.html")
    with open(master_report_path, "w", encoding="utf-8") as rep_f:
        rep_f.write(beautiful_class_html)

# ===================================================
# 🎨 STREAMLIT GRAPHICAL USER INTERFACE
# ===================================================
st.title("🤖 Python LabGrader AI")
st.caption("Track 2 Deployment: Automated Code Assessment, Feedback Engineering, & Performance Analytics")
st.divider()

st.sidebar.header("📥 Professor Input Portal")

if "previous_upload_names" not in st.session_state:
    st.session_state["previous_upload_names"] = []

master_rubric_file_path = os.path.join(BASE_DIR, "master_rubric.txt")
uploaded_rubric_file = st.sidebar.file_uploader("Upload Master Rubric Key (.txt)", type=["txt"])
if uploaded_rubric_file is not None:
    rubric_input = uploaded_rubric_file.read().decode("utf-8")
    with open(master_rubric_file_path, "w", encoding="utf-8") as f:
        f.write(rubric_input)
    st.sidebar.success("Custom Rubric Loaded!")
else:
    if os.path.exists(master_rubric_file_path):
        with open(master_rubric_file_path, "r", encoding="utf-8") as f:
            rubric_input = f.read()
    else:
        rubric_input = "RUBRIC: STUDENT DATA MANAGEMENT PIPELINE (100 Points Total)\n- 30 Points: Encapsulation OOP blueprints accuracy.\n- 40 Points: Weighted data processing arithmetic logic.\n- 20 Points: Edge-case zero safeguards.\n- 10 Points: Docstrings and clean typing."

uploaded_student_files = st.sidebar.file_uploader("Upload Student Scripts (.py)", type=["py"], accept_multiple_files=True)

st.sidebar.markdown(
    """
    <div style='background-color: #F0F9FF; border-left: 4px solid #0EA5E9; padding: 10px; border-radius: 4px; margin-top: -5px; margin-bottom: 15px;'>
        <p style='margin: 0; font-size: 13px; color: #0369A1; font-weight: 600;'>📋 Batch Processing Blueprint Rules:</p>
        <ul style='margin: 5px 0 0 0; padding-left: 18px; font-size: 12px; color: #0C4A6E;'>
            <li><strong>Batch Capacity Limit:</strong> 4 to 5 Student scripts max per execution run.</li>
            <li><strong>File Size Constraints:</strong> Maximum 200MB allowed per single file allocation.</li>
        </ul>
    </div>
    """, 
    unsafe_allow_html=True
)

if uploaded_student_files:
    current_upload_names = [file.name for file in uploaded_student_files]
    
    if current_upload_names != st.session_state["previous_upload_names"]:
        st.session_state["previous_upload_names"] = current_upload_names
        
        old_staged_files = glob.glob(os.path.join(SUBMISSIONS_DIR, "*.py"))
        for old_file in old_staged_files:
            try: os.remove(old_file)
            except Exception: pass
        
        old_reports = glob.glob(os.path.join(BASE_DIR, "Evaluation_Report_*.html")) + glob.glob(os.path.join(BASE_DIR, "Class_Progress_Report.html"))
        for report in old_reports:
            try: os.remove(report)
            except Exception: pass
                
        for uploaded_file in uploaded_student_files:
            target_name = uploaded_file.name if uploaded_file.name.startswith("student_") else f"student_{uploaded_file.name}"
            with open(os.path.join(SUBMISSIONS_DIR, target_name), "w", encoding="utf-8") as f:
                f.write(uploaded_file.read().decode("utf-8"))
                
        st.sidebar.success(f"Workspace staged {len(uploaded_student_files)} fresh scripts!")
elif not uploaded_student_files and st.session_state["previous_upload_names"]:
    st.session_state["previous_upload_names"] = []
    old_staged_files = glob.glob(os.path.join(SUBMISSIONS_DIR, "*.py"))
    for old_file in old_staged_files:
        try: os.remove(old_file)
        except Exception: pass

_, student_registry = load_and_scan_classroom_data()
st.sidebar.markdown(f"**Staged Files Count:** `{len(student_registry)}` Submissions")

# ===================================================
# 🏛 ===================================================
st.sidebar.divider()
st.sidebar.header("💡 Suggested Evaluation Sandbox")
st.sidebar.info(
    "💡 **Testing Suggestion:** Feel free to upload any custom files! "
    "Alternatively, you may use these pre-made test files and sample reports as a quick option to review system output instantly."
)

mock_blueprint_rubric = "RUBRIC: STUDENT DATA MANAGEMENT PIPELINE (100 Points Total)\n- 30 Points: Encapsulation OOP blueprints accuracy.\n- 40 Points: Weighted data processing arithmetic logic.\n- 20 Points: Edge-case zero safeguards.\n- 10 Points: Docstrings and clean typing."

sandboxed_priya_markdown = """
## Final Score: 100/100
### Syntax Status
Passed flawlessly. Class layouts are encapsulated cleanly using proper structural validation methods.

### Logic Status
Passed. Implements robust weighted logic models. Properly injects `ZeroDivisionError` protections handling empty collections cleanly.

### Key Strengths
- Defensive check validations filter invalid scoring scopes securely.
- Complete descriptive function docstrings.

### Teacher Note
Flawless engineering blueprint configuration. Outstanding execution.
"""

sandboxed_arjun_markdown = """
## Final Score: 65/100
### Syntax Status
Passed. Basic constructor hooks satisfy implementation baselines.

### Logic Status
Vulnerable. Lacks calculation error guards. Invoking statistical aggregation prior to appending student elements throws unhandled division exceptions.

### Key Mistakes
- Absolute absence of boundary scope mapping filters.
- Vulnerability to runtime software crash events under empty conditions.

### Teacher Note
Review validation engineering frameworks to anchor runtime state logic safely.
"""

students_sandbox = {
    "Priya (Elite Solution)": {
        "filename": "student_priya.py",
        "code": "class Student:\n    def __init__(self, name):\n        self.grades = {}\n    def add_grade(self, subject, mark, weight=1.0):\n        if 0 <= mark <= 100: self.grades[subject] = [mark, weight]",
        "html": convert_to_styled_html("Student Performance Record: Priya", "LabGrader-AI Official Academic Transcript", sandboxed_priya_markdown)
    },
    "Arjun (Vulnerable Logic)": {
        "filename": "student_arjun.py",
        "code": "class Student:\n    def __init__(self, name):\n        self.grades = {}\n    def get_weighted_average(self):\n        return sum(self.grades.values()) / len(self.grades)",
        "html": convert_to_styled_html("Student Performance Record: Arjun", "LabGrader-AI Official Academic Transcript", sandboxed_arjun_markdown)
    }
}

st.sidebar.markdown("##### 📁 Option A: Sample Input Elements")
st.sidebar.download_button("📋 Download Suggested Rubric Key (.txt)", data=mock_blueprint_rubric, file_name="sample_rubric.txt", use_container_width=True)

selected_sandbox_student = st.sidebar.selectbox("👤 Select a Sample Student Profile:", list(students_sandbox.keys()))
st.sidebar.download_button(label=f"🐍 Download {students_sandbox[selected_sandbox_student]['filename']}", data=students_sandbox[selected_sandbox_student]["code"], file_name=students_sandbox[selected_sandbox_student]["filename"], use_container_width=True)

st.sidebar.markdown("##### 📊 Option B: Pre-Generated Previews")
st.sidebar.download_button(label=f"📄 Preview Sample Transcript ({selected_sandbox_student.split(' ')[0]})", data=students_sandbox[selected_sandbox_student]["html"], file_name=f"Example_Transcript_{selected_sandbox_student.split(' ')[0]}.html", use_container_width=True)

mock_overall_markdown = """
| Student Name | Final Score | Syntax Status | Logic Status | Structural Deficiencies |
|---|---|---|---|---|
| Priya | 100/100 | Passed | Passed | None (Production Baseline) |
| Arjun | 65/100 | Passed | Vulnerable | Missing Zero-Division Safeguards |

## Class Average Calculation
**Total Students Graded:** 2 Submissions
**Class Average Score:** 82.5 / 100

## Pitfall Vulnerability Observations
- Omission of dictionary length constraint mapping prior to invoking division parameters.
"""
mock_overall_html = convert_to_styled_html("Master Class Progress Analytics Report", "LabGrader-AI Collective Batch Summary", mock_overall_markdown)
st.sidebar.download_button(label="📊 Preview Sample Collective Progress Report", data=mock_overall_html, file_name="Example_Class_Progress_Report.html", use_container_width=True)

# ===================================================
# 📊 INTERFACE GRAPHICAL COLUMN WORKSPACES
# ===================================================
col1, col2 = st.columns([1, 1.2])

with col1:
    st.subheader("📋 Active Grading Baseline")
    st.text_area("Live Rubric Matrix Instructions", value=rubric_input, height=320)
    
    if st.button("🚀 Run Autonomous Agent Assessment", type="primary", use_container_width=True):
        if not get_all_active_keys():
            st.error("🔑 Verification Fault: No active API keys discovered in environment configuration.")
        elif not student_registry:
            st.error("No staged student submission files detected to process.")
        else:
            try:
                with st.spinner("Agent pacing system lines and executing active load-balancer rotation..."):
                    process_dynamic_grading(rubric_input)
                st.success("✨ Evaluation Complete! Formatted sheets generated.")
                st.balloons()
                time.sleep(1.0)
                st.rerun()
            except Exception as system_fault:
                st.error(f"⚠️ Operation Interrupted: {system_fault}")

with col2:
    st.subheader("📥 Secure Report Download Center")
    st.info("Results are securely compiled as polished local transcripts. Use the buttons below to download.")
    
    st.markdown("#### 📊 1. Collective Progress Report")
    expected_master_report = os.path.join(BASE_DIR, "Class_Progress_Report.html")
    if os.path.exists(expected_master_report):
        with open(expected_master_report, "r", encoding="utf-8") as f:
            report_data = f.read()
        st.download_button(label="📥 Download Class Progress Report (.html)", data=report_data, file_name="Class_Progress_Report.html", mime="text/html", use_container_width=True)
    else:
        st.caption("Awaiting processing pipeline execution to generate file.")
        
    st.divider()
    
    st.markdown("#### 🧑‍🎓 2. Individual Student Feedback Sheets")
    local_reports = sorted([f for f in os.listdir(BASE_DIR) if f.startswith("Evaluation_Report_") and f.endswith(".html")])
    
    if local_reports:
        selected_file_name = st.selectbox("Select target student file to extract:", local_reports)
        full_selected_path = os.path.join(BASE_DIR, selected_file_name)
        
        with open(full_selected_path, "r", encoding="utf-8") as f:
            student_file_data = f.read()
            
        st.download_button(label="📥 Download Formatted Transcript", data=student_file_data, file_name=selected_file_name, mime="text/html", use_container_width=True)
    else:
        st.caption("No individual student feedback files found on disk.")
        
    st.divider()
    if st.button("🧼 Clear Dashboard & Output History", use_container_width=True):
        clear_all_workspace_data()
        st.success("Dashboard successfully reset to pristine state!")
        time.sleep(0.8)
        st.rerun()