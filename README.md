# 🤖 Python LabGrader AI

 An automated programming laboratory grading assistant, feedback engineering system, and collective classroom analytics pipeline powered by Google Gemini.

---

## 💡 Key Architectural Pillars & Innovations

### 1. Dual-Agent Autonomous Assessment Pipeline
Instead of relying on basic single-prompt setups, our architecture separates grading into a multi-staged agent hierarchy:
* **Agent 1 (The Code Evaluator):** Intercepts student scripts line-by-line to execute syntax validation, logic optimization loops, boundary exception structural checks, and edge-case testing.
* **Agent 2 (The Academic Progress Analyst):** Ingests compiled individual feedback logs to dynamically calculate classroom averages, record common failure trends, and isolate struggling individuals into a dedicated **At-Risk Student Tracker**.

### 2. Enterprise-Grade Multi-API Load Balancing Pool
To fortify the application against free-tier constraints during continuous multi-judge evaluation, the backend implements an autonomous, non-coincidental **API Token Rotator Pool**. Every request cycle randomly picks a distinct, decoupled credential layer, effectively tripling request capacities and shielding execution loops from rate boundaries (`429 Resource Exhausted`).

### 3. Self-Healing Gradient Backoff Pacing
The application features structural pacing layer exceptions handles. If traffic surge spikes return a transient `503 Unavailable` model response from cloud lines, the application catches the event, automatically pauses using a safe incremental time-step buffer, and securely auto-retries the request without rendering fatal error flags or disrupting the client view.

### 4. Direct Environment Credential Isolation
To comply with standard repository protection protocols, the system isolates access codes entirely from raw source tracks. Credentials are pulled natively using runtime memory parameters (`os.environ.get`), rendering the codebase production-ready for secure container hosts like Streamlit Community Cloud.

---

## 🛠️ Local Installation & Setup

1. **Clone the Repository:**
   ```bash
   git clone [https://github.com/Namrata3-patil/Python-LabGrader-AI.git](https://github.com/Namrata3-patil/Python-LabGrader-AI.git)
   cd Python-LabGrader-AI