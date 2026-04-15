# 🤖 AI Interview Bot — Production Edition

A realistic, multi-domain, multi-phase AI-powered interview simulation with authentication, voice interaction, and Supabase data persistence.

---

## ✨ Features

| Feature | Details |
|---------|---------|
| 🔐 **Authentication** | streamlit-authenticator login with YAML credentials |
| 📄 **Resume Analysis** | PDF/DOCX parsing → spaCy NLP → skill extraction → domain detection |
| 📝 **Aptitude Test** | 5 MCQs: quantitative (%, time-work, ratios) + logical (series, patterns) |
| 💻 **Technical Round** | Domain-adaptive questions + voice I/O + follow-up questions |
| 🤝 **HR Round** | Behavioral questions + TextBlob sentiment + keyword matching |
| 🏆 **Dashboard** | Plotly radar + bar charts, Supabase history, AI feedback |
| 🎙️ **Voice** | pyttsx3 TTS + SpeechRecognition STT (Google + Sphinx fallback) |
| 💾 **Database** | Supabase (optional) — graceful local-only fallback |

---

## 🗂️ Project Structure

```
ai-interview-bot/
├── app.py                       Main Streamlit application (4-phase state machine)
├── auth.py                      Authentication module (streamlit-authenticator)
├── resume_parser.py             PDF/DOCX text extraction + skill detection + scoring
├── domain_detector.py           5-domain classifier (data_science/software/finance/business/general)
├── mcq_generator.py             Aptitude + skill-based MCQ generator
├── question_generator.py        Technical Q&A bank + follow-up engine
├── hr_questions.py              HR questions + keyword/sentiment evaluator
├── evaluator.py                 Sentence-transformer cosine similarity scoring
├── voice.py                     pyttsx3 TTS + SpeechRecognition STT
├── database.py                  Supabase CRUD operations
├── utils/
│   ├── scoring.py               Weighted scoring + labels + feedback generation
│   └── helpers.py               Reusable Streamlit UI widgets
├── data/questions/
│   ├── aptitude.json            20 aptitude MCQs
│   ├── data_science.json        Data science technical questions
│   ├── software.json            Software/IT questions
│   ├── finance.json             Finance/accounting questions
│   └── business.json            Business/marketing questions
├── config.yaml                  Auto-created on first run (auth credentials)
├── .env.example                 Supabase env variable template
└── requirements.txt             All dependencies
```

---

## 🚀 Setup & Run

### Step 1 — Install dependencies

```bash
cd c:\Aiagent\ai-interview-bot
pip install -r requirements.txt
```

### Step 2 — Download spaCy model

```bash
python -m spacy download en_core_web_sm
```

### Step 3 — (Optional) Supabase setup

1. Create a project at [supabase.com](https://supabase.com)
2. Copy `.env.example` → `.env`, fill in your URL and key:
   ```
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_KEY=your-anon-key
   ```
3. In Supabase SQL Editor, run:
   ```sql
   CREATE TABLE users (
     id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
     username TEXT UNIQUE NOT NULL,
     email TEXT,
     created_at TIMESTAMPTZ DEFAULT NOW()
   );

   CREATE TABLE interviews (
     id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
     user_id TEXT NOT NULL,
     domain TEXT,
     resume_score INT,
     aptitude_score INT,
     technical_score INT,
     hr_score INT,
     overall_score INT,
     skills TEXT,
     created_at TIMESTAMPTZ DEFAULT NOW()
   );
   ```

> Without `.env`, the app runs in **local-only mode** — all features work except data persistence.

### Step 4 — Run

```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## 🔑 Default Credentials

| Username | Password | Role |
|----------|----------|------|
| `admin` | `admin123` | Admin |
| `demo` | `demo123` | User |

> Credentials are stored in `config.yaml` (auto-created on first run).

---

## 🎙️ Voice Interaction

Voice requires:
- **pyttsx3** — text-to-speech (uses Windows SAPI5)
- **pywin32** — Windows audio driver
- **SpeechRecognition** — microphone capture → text

If unavailable, the app shows a "Text Only" badge and continues without voice.

---

## 📊 Scoring Weights

| Phase | Weight |
|-------|--------|
| Resume Screening | 10% |
| Aptitude Test | 20% |
| Technical Interview | 45% |
| HR Round | 25% |

---

## 🌐 Domain Detection

| Domain | Signals |
|--------|---------|
| Data Science / AI | Python, ML, TensorFlow, pandas, statistics |
| Software / IT | Java, React, Docker, SQL, APIs, DSA |
| Finance | DCF, accounting, Excel, ROI, derivatives |
| Business | Marketing, management, SWOT, Porter's |
| General / Fresher | Fallback when no strong signal detected |
