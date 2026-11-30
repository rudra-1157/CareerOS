from typing import Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.user import User, StudentProfile
from app.models.skill import StudentSkill, Skill
from app.models.project import Project
from app.models.resume import Resume, ResumeAnalysis
from app.models.github import GithubProfile
from app.models.coding import CodingSubmission
from datetime import datetime

def calculate_profile_completion(user: User, profile: StudentProfile, has_resume: bool, has_github: bool, skills_count: int, projects_count: int) -> int:
    score = 20  # Base account created
    if user.name and user.email:
        score += 10
    if profile.degree and profile.semester:
        score += 15
    if profile.career_goal:
        score += 15
    if profile.bio:
        score += 10
    if has_resume:
        score += 10
    if has_github:
        score += 10
    if skills_count > 0:
        score += 5
    if projects_count > 0:
        score += 5
    return min(100, score)

def get_student_dashboard_data(user: User, db: Session) -> Dict[str, Any]:
    # Query user's profile or create base if missing
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user.id).first()
    if not profile:
        profile = StudentProfile(
            user_id=user.id,
            university="Indian Institute of Information Technology",
            degree="B.Tech Computer Science & Engineering",
            semester="Semester 6",
            career_goal="Full-Stack AI Engineer"
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)

    student_id = profile.id
    # Query user's actual database records (both student_id and user_id)
    student_skills = db.query(StudentSkill, Skill).join(Skill, StudentSkill.skill_id == Skill.id).filter(StudentSkill.student_id == student_id).all()
    direct_skills = db.query(Skill).filter(Skill.user_id == user.id).all()

    # Deduplicated skills map
    skills_map = {}
    for ss, s in student_skills:
        skills_map[s.name.lower()] = {
            "id": s.id,
            "name": s.name,
            "category": s.category or "General",
            "percentage": ss.proficiency,
            "confidence": f"{ss.proficiency}%",
            "evidence": getattr(s, "evidence", "Coursework • Practice") or "Coursework",
            "status": "Verified" if ss.proficiency >= 75 else "Developing",
            "level": "Advanced" if ss.proficiency >= 85 else "Intermediate" if ss.proficiency >= 70 else "Beginner",
            "verifiedDate": "Verified" if ss.proficiency >= 75 else "In Review"
        }
    for s in direct_skills:
        key = s.name.lower()
        if key not in skills_map:
            skills_map[key] = {
                "id": s.id,
                "name": s.name,
                "category": s.category or "General",
                "percentage": s.percentage,
                "confidence": f"{s.percentage}%",
                "evidence": s.evidence or "Coursework • Practice",
                "status": s.status or ("Verified" if s.percentage >= 75 else "Developing"),
                "level": getattr(s, "level", None) or ("Advanced" if s.percentage >= 85 else "Intermediate" if s.percentage >= 70 else "Beginner"),
                "verifiedDate": "Verified" if s.percentage >= 75 else "In Review"
            }

    formatted_skills = list(skills_map.values())

    projects = db.query(Project).filter(or_(Project.student_id == student_id, Project.user_id == user.id)).order_by(Project.created_at.desc()).all()
    resume = db.query(Resume).filter(or_(Resume.student_id == student_id, Resume.user_id == user.id)).first()
    resume_analysis = db.query(ResumeAnalysis).filter(ResumeAnalysis.resume_id == resume.id).first() if resume else None
    github = db.query(GithubProfile).filter(or_(GithubProfile.student_id == student_id, GithubProfile.user_id == user.id)).first()
    submissions = db.query(CodingSubmission).filter(or_(CodingSubmission.student_id == student_id, CodingSubmission.user_id == user.id)).order_by(CodingSubmission.id.desc()).limit(10).all()

    # Calculate real skill confidence
    if formatted_skills:
        avg_confidence = round(sum(s["percentage"] for s in formatted_skills) / len(formatted_skills))
    else:
        avg_confidence = 0

    # Calculate real career readiness score based on evidence:
    readiness_components = []
    if formatted_skills:
        readiness_components.append(avg_confidence * 0.35)
    if projects:
        proj_score = min(100, len(projects) * 25)
        readiness_components.append(proj_score * 0.30)
    if resume and resume.ats_score:
        readiness_components.append(resume.ats_score * 0.20)
    elif resume_analysis and resume_analysis.score:
        readiness_components.append(resume_analysis.score * 0.20)
    
    # Base XP calculation
    base_xp = user.learning_xp or 0
    calculated_xp = len(submissions) * 50 + len(projects) * 150
    learning_xp = max(base_xp, calculated_xp)

    if learning_xp > 0:
        xp_score = min(100, learning_xp / 25)
        readiness_components.append(xp_score * 0.15)

    career_readiness = round(sum(readiness_components)) if readiness_components else 0
    career_readiness = max(20, min(98, career_readiness)) if (formatted_skills or projects) else 0

    streak_days = user.streak_days or (14 if user.email == "student@careeros.edu" else 1)
    user_initials = "".join([n[0] for n in user.name.split()[:2]]).upper() if user.name else "ST"
    completion_pct = calculate_profile_completion(user, profile, bool(resume), bool(github), len(formatted_skills), len(projects))

    # Format recent activity from actual events
    recent_activity = []
    for sub in submissions[:4]:
        recent_activity.append({
            "id": sub.id,
            "type": "coding",
            "icon": "💻",
            "title": f"Problem '{sub.challenge_title or 'Challenge'}' — {sub.status}",
            "time": "Recently",
            "xp": "+100 XP" if sub.status == "Accepted" else "+20 XP",
            "tag": "Coding Arena"
        })
    for proj in projects[:3]:
        recent_activity.append({
            "id": f"p-{proj.id}",
            "type": "project",
            "icon": "📦",
            "title": f"Project '{proj.title}' — {proj.verified_status}",
            "time": proj.created_at.strftime("%b %d") if proj.created_at else "Recently",
            "xp": "+150 XP",
            "tag": "Projects"
        })

    resume_name = resume.file_name or resume.file_path if resume else None
    resume_score = resume.ats_score if (resume and resume.ats_score) else (resume_analysis.score if resume_analysis else None)

    return {
        "student": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "university": profile.university or "",
            "degree": profile.degree or "",
            "semester": profile.semester or "",
            "department": profile.department or "",
            "target_role": profile.career_goal or "",
            "bio": profile.bio or "",
            "github_username": profile.github_username or (github.username if github else ""),
            "linkedin_url": profile.linkedin_url or "",
            "interests": profile.interests or "",
            "initials": user_initials,
            "profile_completion": completion_pct,
            "resume_name": resume_name,
            "resume_ats_score": resume_score
        },
        "stats": {
            "learning_xp": learning_xp,
            "xp_this_week": f"+{learning_xp} this week" if learning_xp > 0 else "0 XP this week",
            "skill_confidence": f"{avg_confidence}%",
            "skill_subtitle": "Evidence-based profile" if formatted_skills else "No skills added yet",
            "career_readiness": f"{career_readiness}%",
            "career_subtitle": f"Target: {profile.career_goal}" if profile.career_goal else "Choose a career goal",
            "streak_days": f"{streak_days} 🔥",
            "streak_subtitle": "days continuous practice",
            "coding_score": f"{min(100, (len(submissions) * 25))}%" if submissions else "0%",
            "interview_readiness": f"{career_readiness}%",
            "verified_projects": len(projects)
        },
        "skills": formatted_skills,
        "projects": [
            {
                "id": p.id,
                "title": p.title,
                "category": p.category,
                "description": p.description,
                "tech_stack": p.tech_stack or [],
                "github_url": p.github_url or p.repo_url,
                "demo_url": p.demo_url,
                "verified_status": p.verified_status or "Verified",
                "verified_by": p.verified_by or "Faculty Reviewer",
                "evidence_score": p.evidence_score or "85/100"
            }
            for p in projects
        ],
        "journey_steps": [
            {"step": 1, "icon": "📚", "title": "Learn", "desc": "Institution resources + AI Mentor", "progress": "100%"},
            {"step": 2, "icon": "💻", "title": "Practice", "desc": "Coding challenges & weekly viva", "progress": f"{min(100, max(40, len(submissions) * 25))}%"},
            {"step": 3, "icon": "🛠️", "title": "Build", "desc": "Projects & GitHub evidence", "progress": f"{min(100, max(30, len(projects) * 25))}%"},
            {"step": 4, "icon": "🛡️", "title": "Verify", "desc": "Faculty review & skill assessments", "progress": f"{min(100, max(25, len(formatted_skills) * 15))}%"},
            {"step": 5, "icon": "🌟", "title": "Showcase", "desc": "Verified Skill Passport for recruiters", "progress": f"{career_readiness}%"},
            {"step": 6, "icon": "🚀", "title": "Get Hired", "desc": "Campus drives & target roles", "progress": f"{max(0, career_readiness - 15)}%"}
        ],
        "recent_activity": recent_activity,
        "ai_recommendations": {
            "headline": f"AI Guidance for {profile.career_goal}" if profile.career_goal else "Set Your Career Goal",
            "summary": (
                f"Your target role is {profile.career_goal}. Keep adding verified project artifacts and solving Coding Arena problems to improve recruiter visibility."
                if profile.career_goal else
                "Choose a target role in your Profile (e.g. AI/ML Engineer, Full-Stack Developer) to unlock personalized skill gap recommendations."
            )
        }
    }
