# 🎬 VidBrief — YouTube Transcript Analyzer

> Paste any YouTube link. Get a full AI-powered breakdown in seconds.  
> Powered by **OpenAI GPT-4o** + **Python** + **Flask**.

---

## 📸 What It Does

1. You paste a YouTube URL into the web app
2. It downloads the video's transcript (captions) automatically
3. GPT-4o reads the entire transcript and produces a structured analysis:
   - Video overview & intended audience
   - Key topics covered
   - Top insights & takeaways
   - Section-by-section summary
   - Notable quotes & concepts
   - Action items
   - Gaps & limitations
4. You can read the analysis on screen AND download it as a `.txt` file

---

## 🗂️ Project Structure

```
yt_analyzer/
├── backend.py        ← Core logic: transcript fetch + GPT-4o API
├── server.py         ← Flask web server (connects browser ↔ Python)
├── frontend.html     ← The web UI (paste link, see results)
├── requirements.txt  ← Python libraries to install
├── .env.example      ← Template for your API key (safe to share)
├── .env              ← Your REAL API key (never uploaded to GitHub)
├── .gitignore        ← Tells Git to ignore .env and other private files
└── README.md         ← This file
```

---

## ⚙️ Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

### 2. Install Python Libraries

```bash
pip install -r requirements.txt
```

### 3. Set Up Your API Key

Copy the example env file:

```bash
cp .env.example .env
```

Open `.env` and paste your real OpenAI API key:

```
OPENAI_API_KEY=sk-your-real-key-here
```

> Get your key at: https://platform.openai.com/api-keys  
> ⚠️ Never share your `.env` file — it is blocked from GitHub by `.gitignore`

### 4. Run the Web Server

```bash
python server.py
```

### 5. Open the App

Open your browser and go to:

```
http://localhost:5000
```

Paste any YouTube URL → Click **Analyze →** → Done!

---

## 💻 Using Without the Web UI

You can also run the analyzer directly from the terminal:

```bash
python backend.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

This saves the output to `transcript_VIDEO_ID.txt` in the same folder.

---

## 💰 OpenAI Cost Estimate

| Video Length | Estimated Cost |
|---|---|
| ~10 minutes | $0.01 – $0.03 |
| ~30 minutes | $0.03 – $0.08 |
| ~60 minutes | $0.08 – $0.20 |

After each analysis, the terminal prints the exact token count and cost.  
Monitor your usage at: https://platform.openai.com/usage

---

## 🔧 How It Works (Plain English)

```
Browser (frontend.html)
    │  You paste URL + click Analyze
    ↓
Flask Server (server.py)
    │  Receives the URL
    ↓
backend.py → extract_video_id()
    │  Pulls the 11-character video ID from the URL
    ↓
backend.py → get_transcript()
    │  Downloads captions via youtube-transcript-api
    │  (No YouTube API key needed!)
    ↓
backend.py → analyze_with_gpt()
    │  Sends transcript + Master Prompt to GPT-4o
    │  GPT-4o writes a full structured analysis
    ↓
backend.py → save_to_file()
    │  Saves analysis + raw transcript → transcript_ID.txt
    ↓
Flask sends results back to browser
    │
Browser displays analysis + download link ✅
```

---

## 🛡️ Security — How the API Key is Hidden

Your OpenAI key is stored in a `.env` file on your computer only.  
The `.gitignore` file tells GitHub to **never upload** `.env`.  
The `python-dotenv` library reads the key at runtime — it never appears in code.

```
.env          ← on your computer, NEVER on GitHub  ✅
.env.example  ← safe template, uploaded to GitHub  ✅
.gitignore    ← blocks .env from being uploaded    ✅
```

---

## ❓ Troubleshooting

| Problem | Fix |
|---|---|
| "No transcript available" | Video has captions disabled. Try another video. |
| "API key not found" | Open `.env` and paste your real key |
| "AuthenticationError" | Key is wrong — double-check it at platform.openai.com |
| Port 5000 already in use | Change `port=5000` to `port=5001` in `server.py` |
| pip not recognized | Reinstall Python and check "Add to PATH" |

---

## 🚀 Tech Stack

- **Python 3.10+**
- **OpenAI GPT-4o** — AI analysis
- **youtube-transcript-api** — caption fetching
- **Flask** — web server
- **python-dotenv** — secure key management
- **HTML / CSS / JavaScript** — frontend UI

---

## 📄 License

MIT — free to use, modify, and share.
