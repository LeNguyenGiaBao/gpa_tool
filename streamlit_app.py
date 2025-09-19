import streamlit as st
import json

# Initialize session state
if 'semesters' not in st.session_state:
    st.session_state.semesters = []

def calculate_course_grade(assignments):
    """Calculate weighted average for a course."""
    if not assignments:
        return 0.0
    total_weight = sum(a.get('weight', 0) for a in assignments)
    if total_weight == 0:
        # If no weights, do simple average
        return sum(a['score'] / a['max_score'] * 100 for a in assignments) / len(assignments)
    else:
        weighted_sum = sum((a['score'] / a['max_score']) * a['weight'] for a in assignments)
        return (weighted_sum / total_weight) * 100

def grade_to_gpa(percentage):
    """Convert percentage to 4.0 GPA scale (customize as needed)"""
    if percentage >= 93: return 4.0
    elif percentage >= 90: return 3.7
    elif percentage >= 87: return 3.3
    elif percentage >= 83: return 3.0
    elif percentage >= 80: return 2.7
    elif percentage >= 77: return 2.3
    elif percentage >= 73: return 2.0
    elif percentage >= 70: return 1.7
    elif percentage >= 67: return 1.3
    elif percentage >= 63: return 1.0
    elif percentage >= 60: return 0.7
    else: return 0.0

# App Title
st.title("🎓 GPA Calculator by Semester")

# ===== IMPORT / EXPORT SECTION =====
st.markdown("## 📥 Import / Export Data")

col1, col2 = st.columns(2)

with col1:
    uploaded_file = st.file_uploader("📤 Upload Saved GPA Data (.json)", type=["json"])
    if uploaded_file is not None:
        try:
            data = json.load(uploaded_file)
            # Validate structure (basic check)
            if isinstance(data, list) and all(
                isinstance(sem, dict) and
                "name" in sem and
                "courses" in sem and
                isinstance(sem["courses"], list)
                for sem in data
            ):
                st.session_state.semesters = data
                st.success("✅ Data imported successfully!")
                st.rerun()
            else:
                st.error("❌ Invalid file structure. Please upload a valid GPA data file.")
        except Exception as e:
            st.error(f"❌ Error reading file: {e}")

with col2:
    if st.session_state.semesters:
        json_data = json.dumps(st.session_state.semesters, indent=2)
        st.download_button(
            "📥 Download Current Data (.json)",
            data=json_data,
            file_name="gpa_data.json",
            mime="application/json"
        )
    else:
        st.info("💾 Add semesters to enable export.")

st.markdown("---")

# ===== MAIN GPA CALCULATOR =====
# Add Semester Button
if st.button("➕ Add Semester"):
    st.session_state.semesters.append({
        "name": f"Semester {len(st.session_state.semesters) + 1}",
        "courses": []
    })

# Display Semesters
for i, semester in enumerate(st.session_state.semesters):
    with st.expander(f"📌 {semester['name']} (Click to expand)", expanded=False):
        
        # Edit semester name
        semester_name = st.text_input(f"Semester Name", value=semester["name"], key=f"sem_name_{i}")
        st.session_state.semesters[i]["name"] = semester_name

        # Add Course Button
        if st.button(f"➕ Add Course to {semester_name}", key=f"add_course_{i}"):
            st.session_state.semesters[i]["courses"].append({
                "name": "New Course",
                "assignments": []
            })

        # Display Courses
        for j, course in enumerate(semester["courses"]):
            with st.expander(f"📘 {course['name']}", expanded=False):
                
                # Edit course name
                course_name = st.text_input("Course Name", value=course["name"], key=f"course_name_{i}_{j}")
                st.session_state.semesters[i]["courses"][j]["name"] = course_name

                # Add Assignment Button
                if st.button(f"➕ Add Assignment to {course_name}", key=f"add_assign_{i}_{j}"):
                    st.session_state.semesters[i]["courses"][j]["assignments"].append({
                        "name": "New Assignment",
                        "score": 0.0,
                        "max_score": 100.0,
                        "weight": 0.0
                    })

                # Display Assignments
                for k, assignment in enumerate(course["assignments"]):
                    cols = st.columns([3, 2, 2, 2, 1])
                    with cols[0]:
                        name = st.text_input("Name", value=assignment["name"], key=f"name_{i}_{j}_{k}")
                    with cols[1]:
                        score = st.number_input("Score", value=float(assignment["score"]), min_value=0.0, step=1.0, key=f"score_{i}_{j}_{k}")
                    with cols[2]:
                        max_score = st.number_input("Max", value=float(assignment["max_score"]), min_value=1.0, step=1.0, key=f"max_{i}_{j}_{k}")
                    with cols[3]:
                        weight = st.number_input("Weight (0-1)", value=float(assignment["weight"]), min_value=0.0, max_value=1.0, step=0.05, key=f"weight_{i}_{j}_{k}")
                    with cols[4]:
                        if st.button("🗑️", key=f"del_assign_{i}_{j}_{k}"):
                            st.session_state.semesters[i]["courses"][j]["assignments"].pop(k)
                            st.rerun()

                    # Update assignment
                    st.session_state.semesters[i]["courses"][j]["assignments"][k] = {
                        "name": name,
                        "score": score,
                        "max_score": max_score,
                        "weight": weight
                    }

                # Calculate and display course grade
                grade_percent = calculate_course_grade(course["assignments"])
                gpa = grade_to_gpa(grade_percent)
                st.success(f"📊 Course Grade: {grade_percent:.1f}% → GPA: {gpa:.2f}")

                # Delete Course Button
                if st.button(f"🗑️ Delete Course: {course_name}", key=f"del_course_{i}_{j}"):
                    st.session_state.semesters[i]["courses"].pop(j)
                    st.rerun()

        # Calculate Semester GPA
        if semester["courses"]:
            total_gpa = sum(grade_to_gpa(calculate_course_grade(c["assignments"])) for c in semester["courses"])
            semester_gpa = total_gpa / len(semester["courses"])
            st.info(f"📈 Semester GPA: {semester_gpa:.2f}")

        # Delete Semester Button
        if st.button(f"🗑️ Delete Semester: {semester_name}", key=f"del_semester_{i}"):
            st.session_state.semesters.pop(i)
            st.rerun()

# Calculate Overall GPA
if st.session_state.semesters:
    all_course_gpas = []
    for sem in st.session_state.semesters:
        for course in sem["courses"]:
            grade_percent = calculate_course_grade(course["assignments"])
            gpa = grade_to_gpa(grade_percent)
            all_course_gpas.append(gpa)
    
    if all_course_gpas:
        overall_gpa = sum(all_course_gpas) / len(all_course_gpas)
        st.success(f"🎯 Overall GPA: {overall_gpa:.2f}")

# Optional: Reset Button
st.markdown("---")
if st.button("🔄 Reset All Data"):
    st.session_state.semesters = []
    st.rerun()
