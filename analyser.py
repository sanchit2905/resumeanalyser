"""PDF text extraction and deterministic résumé feedback."""

from functools import lru_cache
from io import BytesIO
import re

from pypdf import PdfReader
import spacy
from spacy.matcher import PhraseMatcher

import courses

SECTIONS = {
    "Education": (10, "education|academic background"),
    "Objectives": (10, "objectives?|goals?"),
    "Experience": (20, "experience|work experience|professional experience"),
    "Interests": (10, "interests|hobbies"),
    "Skills": (10, "skills|technical skills"),
    "Projects": (20, "projects|personal projects|selected projects"),
    "Achievements": (20, "achievements|awards"),
}

TRACKS = {
    "Data science": (
        [
            "tensorflow",
            "keras",
            "pytorch",
            "c",
            "c++",
            "ai",
            "machine learning",
            "deep Learning",
            "flask",
            "streamlit",
            "python",
            "pandas",
            "numpy",
            "scikit-learn",
        ],
        [
            "Data Visualization",
            "Predictive Analysis",
            "Statistical Modeling",
            "Data Mining",
            "Clustering & Classification",
            "Data Analytics",
            "Quantitative Analysis",
            "Web Scraping",
            "ML Algorithms",
            "Keras",
            "Pytorch",
            "Probability",
            "Scikit-learn",
            "Tensorflow",
            "Flask",
            "Streamlit",
        ],
        courses.ds_course,
    ),
    "Web development": (
        [
            "react",
            "django",
            "nodejs",
            "react js",
            "nextjs",
            "php",
            "laravel",
            "mongodb",
            "sql",
            "javascript",
            "angular js",
            "c#",
            "flask",
            "api",
            "html",
            "css",
        ],
        [
            "HTML",
            "CSS",
            "JavaScript",
            "React.js",
            "Vue.js",
            "Angular",
            "Node.js",
            "Express.js",
            "Django",
            "Flask",
            "Bootstrap",
            "Tailwind CSS",
            "SASS",
            "Redux",
            "Vuex",
            "REST API",
            "GraphQL",
            "MySQL",
            "MongoDB",
            "PostgreSQL",
            "Git",
            "GitHub",
            "Netlify",
            "Vercel",
            "Docker",
        ],
        courses.web_course,
    ),
    "Android": (
        ["android", "android development", "flutter", "kotlin", "xml", "kivy"],
        [
            "Java",
            "Kotlin",
            "XML",
            "Android Studio",
            "Gradle",
            "Jetpack Compose",
            "Firebase",
            "SQLite",
            "Room Database",
            "Retrofit",
            "Volley",
            "REST API",
            "MVVM",
            "MVP",
            "Data Binding",
            "LiveData",
            "Coroutines",
            "Dagger Hilt",
            "Koin",
            "Git",
            "GitHub",
        ],
        courses.android_course,
    ),
    "iOS": (
        ["ios", "ios development", "swift", "cocoa", "cocoa touch", "xcode"],
        [
            "Swift",
            "Objective-C",
            "Xcode",
            "Cocoa Touch",
            "UIKit",
            "Core Data",
            "Core Animation",
            "Core Graphics",
            "Core Location",
            "Core ML",
            "ARKit",
            "MapKit",
            "Firebase",
            "Alamofire",
            "RxSwift",
            "Combine",
            "Git",
            "GitHub",
        ],
        courses.ios_course,
    ),
    "UI/UX": (
        [
            "ux",
            "adobe xd",
            "figma",
            "zeplin",
            "balsamiq",
            "ui",
            "prototyping",
            "wireframes",
            "storyframes",
            "adobe photoshop",
            "photoshop",
        ],
        [
            "Adobe XD",
            "Figma",
            "Sketch",
            "InVision",
            "Zeplin",
            "Balsamiq",
            "Wireframes",
            "Prototyping",
            "User Research",
            "User Testing",
            "User Flows",
            "Adobe Illustrator",
            "Adobe Photoshop",
            "UI Design",
            "UX Design",
            "Interaction Design",
            "Visual Design",
            "Design Thinking",
            "User-Centered Design",
            "Responsive Design",
        ],
        courses.uiux_course,
    ),
}


def read_pdf(data):
    if len(data) > 5_000_000:
        raise ValueError("File exceeds 5 MB")
    pdf = PdfReader(BytesIO(data))
    if pdf.is_encrypted or not 1 <= len(pdf.pages) <= 10:
        raise ValueError("Unsupported PDF")
    text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    if not text.strip():
        raise ValueError("No selectable text")
    return text, len(pdf.pages)


@lru_cache(maxsize=1)
def matcher():
    nlp = spacy.blank("en")
    rules = PhraseMatcher(nlp.vocab, attr="LOWER")
    for name, (terms, _, _) in TRACKS.items():
        rules.add(name, [nlp.make_doc(term) for term in terms])
    return nlp, rules


def analyse(text):
    nlp, rules = matcher()
    doc = nlp.make_doc(text)
    matches = sorted(rules(doc), key=lambda m: (m[1], m[0]))
    skills = list(
        dict.fromkeys(doc[start:end].text.lower() for _, start, end in matches)
    )
    track = doc.vocab.strings[matches[0][0]] if matches else None
    points = {}
    for name, (weight, pattern) in SECTIONS.items():
        found = re.search(
            r"^[ \t]*(?:" + pattern + r")[ \t]*(?::|$)", text, re.I | re.M
        )
        points[name] = (
            (5 if name == "Skills" and len(skills) > 15 else weight) if found else 0
        )
    email = re.search(r"[\w.+-]+@[\w.-]+\.\w+", text)
    phone = re.search(r"(?<!\d)\+?\d[\d ().-]{7,17}\d(?!\d)", text)
    return dict(
        name=next((s.strip() for s in text.splitlines() if s.strip()), "")[:100],
        email=email.group() if email else "",
        phone=phone.group() if phone else "",
        skills=skills,
        track=track,
        points=points,
    )
