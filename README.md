# Resume Analyser

A Streamlit application that reads a PDF résumé, identifies technical skills and suggests courses. Each point on the section checklist maps to a heading the reader can verify.

![Python 3.11](https://img.shields.io/badge/Python-3.11-1f6eb3) ![Streamlit](https://img.shields.io/badge/UI-Streamlit-374151) ![spaCy](https://img.shields.io/badge/NLP-spaCy-087e83)

## Features

- Extract selectable PDF text, page count and contact details.
- Match skills across data science, web development, Android, iOS and UI/UX.
- Review seven sections and see which headings were missed.
- Browse recommended skills, courses and interview preparation videos.
- Optionally save reports and explore score distributions in an admin dashboard.

## Application Preview

![Resume details and the section checklist for a synthetic one-page PDF](preview.png)

The sample earned 60 points for Education, Skills, Projects and Achievements. The score measures heading coverage only. It cannot assess an applicant’s qualifications.

## Analysis Flow

### Resume Review

1. Upload a trusted, unlocked PDF with selectable text, up to ten pages and 5 MB.
2. Check the proposed name and email. The parser uses the first nonempty line as the name and patterns to locate contact details.
3. Review the matched phrases. The first recognized skill determines the recommendation track.
4. Adjust the course slider to explore the catalogue. Saving a report is optional.

### Section Scoring

Experience, Projects and Achievements receive 20 points each. Education, Objectives, Interests and Skills receive 10 each. The original rubric reduces Skills to 5 points above 15 distinct matches. Headings must occupy a line or precede a colon. The experience label uses page count alone.

## Architecture

```mermaid
flowchart TD
    A[PDF upload] --> B[pypdf text extraction]
    B --> C[spaCy phrase matching]
    B --> D[Section checklist]
    C --> E[Course catalogue]
    E --> F[Streamlit report]
    D --> F
    F -->|Save my report| G[(MySQL)]
    G --> H[Admin charts and CSV]
```

## Technology Stack

- Python 3.11 and Streamlit
- pypdf and spaCy PhraseMatcher
- pandas, Plotly, PyMySQL and MySQL

## Installation and Execution

```sh
git clone https://github.com/sanchit2905/resumeanalyser.git
cd resumeanalyser
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python -m streamlit run main.py --server.address 127.0.0.1
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. Open the local URL printed by Streamlit. The English tokenizer runs without a downloaded language model. Scanned images need OCR before upload.

## Database

The default mode runs in memory. To enable saved reports, create a separate MySQL database and grant a dedicated account CREATE, INSERT and SELECT on that database. Set the following environment variables before starting Streamlit.

| Variables | Purpose |
| --- | --- |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Enable saving to the selected database |
| `DB_HOST`, `DB_PORT` | Default to localhost and 3306 |
| `DB_SOCKET` | Optional local Unix socket |
| `ADMIN_USER`, `ADMIN_PASSWORD` | Enable the Admin view with a separate login |

The first save creates `user_data`. The table holds name, email, timestamp, page count, label, score, skills and recommendations. Admins can view distributions and download CSV reports.

## Project Structure

```text
resumeanalyser/
├── main.py            Streamlit interface and admin view
├── analyser.py        PDF extraction, matching and scoring
├── courses.py         Course and video catalogue
├── storage.py         MySQL operations and CSV export
├── test_analyser.py   Regression tests
├── image.png          Application illustration
├── preview.png        Synthetic example
├── requirements.txt
└── README.md
```

## Security

Run locally with trusted documents. Use synthetic data for demonstrations. The app does not write uploaded PDFs to disk. Saved reports and exports contain personal data. Keep credentials outside Git and restrict database access. The built-in admin form is intended for local use.

## Author

Sanchit Narang · Portfolio version

B.Tech - Artificial Intelligence & Machine Learning

Original project credit — [Ayesha Khurana, ResumeAnalyser](https://github.com/ayeshakhurana/ResumeAnalyser/tree/8370d169576e2081dec1eec216cf18bc09ee4e8d). This version retains the course catalogue and illustration, updates PDF parsing and scoring, and makes storage optional.
