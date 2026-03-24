"""
YouTube Transcript Analyzer — Powered by ChatGPT (GPT-4o)
==========================================================
This script does 3 things:
1. Takes a YouTube video URL
2. Downloads the transcript (captions/subtitles)
3. Sends it to OpenAI's GPT-4o with a Master Prompt
4. Saves the full analysis + raw transcript as a .txt file

HOW TO RUN FROM TERMINAL (without web UI):
  python backend.py "https://www.youtube.com/watch?v=abc123"
"""

# ─────────────────────────────────────────────
# STEP 1: Import the tools (libraries) we need
# ─────────────────────────────────────────────
# youtube_transcript_api → fetches captions from YouTube
# openai                 → talks to ChatGPT (GPT-4o)
# dotenv / load_dotenv   → reads your .env file so your key stays hidden
# re                     → helps us find the video ID inside a URL
# os                     → reads environment variables
# sys                    → reads command-line arguments

from youtube_transcript_api import YouTubeTranscriptApi
from openai import OpenAI
from dotenv import load_dotenv
import re
import os
import sys

# ─────────────────────────────────────────────
# STEP 2: Load the .env file
# ─────────────────────────────────────────────
# load_dotenv() reads your .env file (which is on your computer but
# NEVER uploaded to GitHub) and loads OPENAI_API_KEY into memory.
#
# Your .env file looks like this:
#   OPENAI_API_KEY=sk-your-real-key-here
#
# That file is blocked from GitHub by .gitignore — your key stays private
# even when you share your entire codebase publicly.

load_dotenv()  # ← This is the magic line that reads .env

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

# Give a clear error if the key is missing or still the placeholder
if not OPENAI_API_KEY or OPENAI_API_KEY == "sk-your-openai-api-key-here":
    print("\n❌ ERROR: OpenAI API key not found or not set!")
    print("   1. Open the .env file in this folder")
    print("   2. Replace the placeholder with your real key:")
    print("      OPENAI_API_KEY=sk-your-actual-key-here")
    print("   3. Save the file and run the server again\n")
    sys.exit(1)


# ─────────────────────────────────────────────
# STEP 3: The Master Prompt
# ─────────────────────────────────────────────
# This is the instruction we give GPT-4o BEFORE showing it the transcript.
# Think of it as a briefing document for a very smart assistant.

MASTER_PROMPT = """You are an expert content analyst and knowledge synthesizer.
You have been given the full transcript of a YouTube video.

Your job is to produce a COMPELLING, DETAILED, and WELL-STRUCTURED analysis that includes:

1. 🎯 VIDEO OVERVIEW
   - What is this video about? (2-3 sentences, written like a human summary)
   - Who is the intended audience?
   - What problem does it solve or what value does it deliver?

2. 🔑 KEY TOPICS COVERED
   - List every major topic discussed, with a brief explanation of each
   - Use clear headings and bullet points

3. 💡 TOP INSIGHTS & TAKEAWAYS
   - What are the most important ideas a viewer should walk away with?
   - Include specific details, examples, or frameworks mentioned

4. 📋 STRUCTURED SUMMARY
   - A section-by-section breakdown of what was discussed
   - Keep the flow of the original video intact

5. 🧠 DEEP DIVE: NOTABLE QUOTES OR CONCEPTS
   - Highlight anything particularly insightful, surprising, or quotable
   - Explain WHY each one matters

6. ✅ ACTION ITEMS (if applicable)
   - What can the viewer DO after watching this video?
   - Any tools, resources, or next steps mentioned?

7. ⚠️ GAPS OR LIMITATIONS (if any)
   - What did the video NOT cover that would be useful?
   - Any opinions or claims that should be verified?

Write in a clear, engaging tone. Do NOT just list facts — synthesize them into something
a reader would find genuinely useful, even if they never watch the video.

Here is the transcript:
"""


# ─────────────────────────────────────────────
# STEP 4: Extract Video ID from URL
# ─────────────────────────────────────────────
def extract_video_id(url: str) -> str:
    """
    Extracts the 11-character YouTube video ID from any valid URL format.

    Supports:
      https://www.youtube.com/watch?v=VIDEO_ID
      https://youtu.be/VIDEO_ID
      https://www.youtube.com/embed/VIDEO_ID
    """
    patterns = [
        r"(?:v=)([a-zA-Z0-9_-]{11})",
        r"(?:youtu\.be/)([a-zA-Z0-9_-]{11})",
        r"(?:embed/)([a-zA-Z0-9_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    raise ValueError(f"Could not extract a valid YouTube video ID from: {url}")


# ─────────────────────────────────────────────
# STEP 5: Download Transcript from YouTube
# ─────────────────────────────────────────────
def get_transcript(video_id: str) -> str:
    """
    Downloads the transcript for a YouTube video.
    Returns all spoken text joined into one big string.
    """
    print(f"📥 Fetching transcript for video ID: {video_id} ...")

    try:
        fetcher = YouTubeTranscriptApi()
        transcript_list = fetcher.fetch(video_id)
        full_text = " ".join([entry.text for entry in transcript_list])
        print(f"✅ Transcript fetched! Total characters: {len(full_text):,}")
        return full_text

    except Exception as e:
        raise RuntimeError(
            f"Could not fetch transcript. Possible reasons:\n"
            f"  • Video has captions disabled\n"
            f"  • Video is private or age-restricted\n"
            f"  • Invalid video ID\n"
            f"Original error: {str(e)}"
        )


# ─────────────────────────────────────────────
# STEP 6: Send Transcript to GPT-4o
# ─────────────────────────────────────────────
def analyze_with_gpt(transcript: str) -> str:
    """
    Sends the transcript to OpenAI GPT-4o with the Master Prompt.
    Returns GPT's complete analysis as a string.
    """
    print("🤖 Sending transcript to GPT-4o for analysis...")

    client = OpenAI(api_key=OPENAI_API_KEY)

    # Trim very long transcripts to fit GPT-4o's context window safely
    max_chars = 60_000
    if len(transcript) > max_chars:
        print(f"⚠️  Long transcript — trimming to {max_chars:,} chars...")
        transcript = transcript[:max_chars] + "\n\n[Transcript trimmed due to length]"

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": "You are an expert content analyst. Produce detailed, well-structured analyses of video transcripts."
            },
            {
                "role": "user",
                "content": MASTER_PROMPT + transcript
            }
        ],
        max_tokens=4096,
        temperature=0.7,
    )

    analysis = response.choices[0].message.content

    # Show token usage so you can monitor your OpenAI credit spend
    usage = response.usage
    print(f"✅ GPT-4o analysis complete!")
    print(f"   Tokens — Prompt: {usage.prompt_tokens:,} | Response: {usage.completion_tokens:,} | Total: {usage.total_tokens:,}")
    print(f"   Estimated cost: ~${(usage.total_tokens / 1000) * 0.005:.4f} USD")

    return analysis


# ─────────────────────────────────────────────
# STEP 7: Save Results to a .txt File
# ─────────────────────────────────────────────
def save_to_file(video_id: str, transcript: str, analysis: str) -> str:
    """
    Saves the GPT-4o analysis and raw transcript into a .txt file.
    Returns the filename.
    """
    filename = f"transcript_{video_id}.txt"

    with open(filename, "w", encoding="utf-8") as f:
        f.write("=" * 70 + "\n")
        f.write("YOUTUBE VIDEO TRANSCRIPT ANALYSIS\n")
        f.write(f"Powered by: OpenAI GPT-4o\n")
        f.write(f"Video ID: {video_id}\n")
        f.write("=" * 70 + "\n\n")

        f.write("📊 GPT-4o ANALYSIS\n")
        f.write("-" * 70 + "\n")
        f.write(analysis)
        f.write("\n\n")

        f.write("=" * 70 + "\n")
        f.write("📜 RAW TRANSCRIPT\n")
        f.write("-" * 70 + "\n")
        f.write(transcript)
        f.write("\n")

    print(f"💾 Output saved to: {filename}")
    return filename


# ─────────────────────────────────────────────
# STEP 8: Main Pipeline
# ─────────────────────────────────────────────
def process_youtube_video(youtube_url: str) -> dict:
    """
    Full pipeline: URL → Video ID → Transcript → GPT-4o → Saved File
    Returns a dictionary with all results.
    """
    print("\n🚀 Starting YouTube Transcript Analyzer (GPT-4o Edition)...\n")

    video_id   = extract_video_id(youtube_url)
    transcript = get_transcript(video_id)
    analysis   = analyze_with_gpt(transcript)
    filename   = save_to_file(video_id, transcript, analysis)

    print(f"\n🎉 Done! File saved: {filename}\n")

    return {
        "video_id": video_id,
        "transcript": transcript,
        "analysis": analysis,
        "filename": filename,
        "transcript_length": len(transcript),
    }


# ─────────────────────────────────────────────
# STEP 9: Run from Terminal (optional)
# ─────────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:   python backend.py <youtube_url>")
        print('Example: python backend.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"')
        sys.exit(1)

    url = sys.argv[1]
    result = process_youtube_video(url)

    print("\n--- GPT-4o ANALYSIS PREVIEW (first 600 chars) ---")
    print(result["analysis"][:600])
    print("...\n")
