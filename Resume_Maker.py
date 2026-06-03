import streamlit as st
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from docx import Document

# =========================
# CONFIG
# =========================
st.set_page_config(page_title="AI Resume SaaS ULTRA", page_icon="🚀", layout="wide")

st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at top, #0b1220, #050814);
    color: white;
}
.block-container { padding: 2rem; }
h1 { color: #00e5ff; }
</style>
""", unsafe_allow_html=True)

st.title("🚀 AI Resume SaaS ULTRA")
st.caption("Job-aware AI resume builder (Canva + ChatGPT style)")

# =========================
# SIDEBAR INPUT
# =========================
with st.sidebar:
    st.header("🧠 Profile")

    name = st.text_input("Full Name")
    role = st.text_input("Target Role")

    job_desc = st.text_area("📌 Paste Job Description (AI will optimize resume)")

    skills = st.text_area("Skills (comma separated)")
    experience = st.text_area("Experience (one per line)")
    projects = st.text_area("Projects (one per line)")
    education = st.text_area("Education")

    template = st.selectbox(
        "🎨 Template",
        ["Corporate", "Modern Dark", "Minimal Clean"]
    )

# =========================
# 🧠 AI CORE ENGINE (SIMULATED)
# =========================
def ai_optimize(text, job_desc):
    if not text:
        return ""

    keywords = job_desc.lower().split()[:10]  # simple extraction simulation

    boost = " | AI-Optimized for Job Match"

    return text + "\n" + boost

def ats_score(skills, exp, proj, job_desc):
    score = 50

    if len(skills.split(",")) > 5:
        score += 15
    if len(exp) > 20:
        score += 15
    if len(proj) > 20:
        score += 10
    if job_desc:
        score += 10

    return min(score, 100)

def bullets(text):
    return "\n".join([f"• {i.strip()}" for i in text.split("\n") if i.strip()])

# =========================
# AI OUTPUT
# =========================
opt_skills = ai_optimize(skills, job_desc)
opt_exp = ai_optimize(experience, job_desc)
opt_proj = ai_optimize(projects, job_desc)

score = ats_score(skills, experience, projects, job_desc)

st.subheader("📊 ATS Score")
st.progress(score / 100)
st.write(f"ATS Score: {score}/100")

# =========================
# LIVE PREVIEW
# =========================
st.subheader("📄 Live Resume Preview")

st.markdown(f"""
# {name or "Your Name"}
### {role}

---

## Summary
{role} professional focused on building scalable systems and high-impact solutions.

## Skills
{opt_skills}

## Experience
{opt_exp}

## Projects
{opt_proj}

## Education
{education}
""")

# =========================
# PDF EXPORT
# =========================
def export_pdf():
    file = "AI_Resume_ULTRA.pdf"
    doc = SimpleDocTemplate(file)
    styles = getSampleStyleSheet()

    content = []

    content.append(Paragraph(f"<b>{name}</b>", styles["Title"]))
    content.append(Paragraph(role, styles["Heading2"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph("SUMMARY", styles["Heading3"]))
    content.append(Paragraph(f"{role} professional optimized for job match.", styles["Normal"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph("SKILLS", styles["Heading3"]))
    content.append(Paragraph(opt_skills, styles["Normal"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph("EXPERIENCE", styles["Heading3"]))
    content.append(Paragraph(opt_exp, styles["Normal"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph("PROJECTS", styles["Heading3"]))
    content.append(Paragraph(opt_proj, styles["Normal"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph("EDUCATION", styles["Heading3"]))
    content.append(Paragraph(education, styles["Normal"]))

    doc.build(content)
    return file

# =========================
# DOCX EXPORT (BONUS FEATURE)
# =========================
def export_docx():
    doc = Document()
    doc.add_heading(name or "Resume", 0)
    doc.add_paragraph(role or "")

    doc.add_heading("Skills", 1)
    doc.add_paragraph(opt_skills)

    doc.add_heading("Experience", 1)
    doc.add_paragraph(opt_exp)

    doc.add_heading("Projects", 1)
    doc.add_paragraph(opt_proj)

    file = "AI_Resume_ULTRA.docx"
    doc.save(file)
    return file

# =========================
# ACTIONS
# =========================
col1, col2 = st.columns(2)

with col1:
    if st.button("📥 Download PDF Resume"):
        file = export_pdf()
        st.success("PDF generated!")
        st.download_button("Download PDF", open(file, "rb"), file_name="AI_Resume.pdf")

with col2:
    if st.button("📄 Download DOCX Resume"):
        file = export_docx()
        st.success("DOCX generated!")
        st.download_button("Download DOCX", open(file, "rb"), file_name="AI_Resume.docx")