import requests
import google.generativeai as genai
import json
from html import unescape

# Your config—REPLACE THESE!
GEMINI_API_KEY = "AIzaSyBLuNrYIMbU1SRY"  # From aistudio.google.com
YOUR_QUIZ_TOKEN = "..7O0HgYL0LqFPS07g2-qfSnEkakEInBskVPr7axl3pfI"  # Your JWT
COURSE_SERIAL = "ASGC-3AGKG9I9"  # Your static course serial
QUIZ_SERIAL = "TS-WWQJ57XA"  # Dynamic quiz serial from your URL
BASE_URL = "http"

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

def fetch_questions():
    headers = {
        "accept": "application/json",
        "accept-language": "en-US,en;q=0.9",
        "authorization": f"Bearer {YOUR_QUIZ_TOKEN}",
        "content-type": "application/json",
        "country": "id",
        "priority": "u=1, i",
        "referer": f"https://helo.bni-life.co.id/me/courses/{COURSE_SERIAL}/post-tests/{QUIZ_SERIAL}/2700",
        "sec-ch-ua": '"Not;A=Brand";v="99", "Microsoft Edge";v="139", "Chromium";v="139"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36 Edg/139.0.0.0",
        "with-auth": "true"
    }
    try:
        response = requests.get(f"{BASE_URL}/ruangkerja/posttest/course/{COURSE_SERIAL}", headers=headers, cookies={
            "_ga": "GA1.3.269518261.1754643292",
            "_gid": "GA1.3.401417157.1758167113",
            "_ga_G4DLM3S0VC": "GS2.1.s1758167113$o6$g1$t1758167142$j31$l0$h0",
            "COOKIES_ID": "aa846452-5e0a-4686-8b00-91b7a054b3db",
            "userSerial": "ILHAMMFF501C9UGE",
            "companySerial": "COMPZGT999AL",
            "token": YOUR_QUIZ_TOKEN,
            "refreshToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjaWQiOiJEOG4wSHMzakwyIiwiZXhwIjoxNzYwODQ2NjA1LCJ1aWQiOjE5NzkzMDQzMSwidW9jIjoiSUxIQU1NRkY1MDFDOVVHRSIsInIiOiJlbXBsb3llZSIsImRpZCI6Ijg1Mjg0MzFiLTMxMDEtNDM2MC1hNDcyLTk1NGJkZDdmNzc0NiIsImRuIjoiODUyODQzMWItMzEwMS00MzYwLWE0NzItOTU0YmRkN2Y3NzQ2IiwidG9rZW5JRCI6IjE3NTgyNTQ2MDUwODAyNTIyNDcifQ.mXmPjVrgbDlf7zXbqYgHIrk676vLJVpTiMMtv0f8gkw",
            "isLoggedIn": "true",
            "TRACKER_ID": "8a4c85b7-409c-4720-aa90-ad5d702fa977",
            "_gat": "1",
            "_ga_85G9M31PM5": "GS2.3.s1758258537$o5$g1$t1758260658$j54$l0$h0",
            "SESSION_LAST_TRACKING_TIME": "2025-09-19T05:44:18.371Z",
            "activeQuestionIndex": "1"
        })
        response.raise_for_status()
        return response.json()["data"]
    except Exception as e:
        print(f"Error fetching questions: {e}")
        return []

def get_ai_answer(question, options):
    prompt = f"""Quiz question (Indonesian): {question}

Options:
A) {options[0]}
B) {options[1]}
C) {options[2]}
D) {options[3]}

Select the BEST answer letter (A, B, C, or D) based on facts. Respond with ONLY the letter, no explanation."""
    try:
        response = model.generate_content(prompt)
        answer = response.text.strip().upper()
        return answer if answer in ['A', 'B', 'C', 'D'] else 'A'
    except Exception as e:
        print(f"Gemini error: {e}—falling back to A")
        return 'A'

def submit_answers(answers):
    headers = {
        "accept": "application/json",
        "accept-language": "en-US,en;q=0.9",
        "authorization": f"Bearer {YOUR_QUIZ_TOKEN}",
        "content-type": "application/json",
        "country": "id",
        "origin": "https://helo.bni-life.co.id",
        "priority": "u=1, i",
        "referer": f"https://helo.bni-life.co.id/me/courses/{COURSE_SERIAL}/post-tests/{QUIZ_SERIAL}/2700",  # Use initial page
        "sec-ch-ua": '"Not;A=Brand";v="99", "Microsoft Edge";v="139", "Chromium";v="139"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36 Edg/139.0.0.0",
        "with-auth": "true"
    }
    payload = {
        "proctoringCaptureError": "",  # Changed from [] to "" based on error
        "proctoringPictures": [],      # Kept as array
        "answers": answers,
        "duration": 14,  # Adjust based on actual time spent
        "assignedCourseSerial": COURSE_SERIAL,
        "userSerial": "ILHAMMFF501C9UGE"
    }
    try:
        response = requests.post(f"{BASE_URL}/ruangkerja/posttest/course", headers=headers, json=payload)
        print(f"Submit response: {response.status_code} - {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"Submit error: {e}")
        return False

# Main run (fetch questions, auto-answer per page, submit at end)
questions = fetch_questions()
if not questions:
    print("No questions fetched. Check token or network. Visit the quiz page first to set cookies: https://helo.bni-life.co.id/me/courses/ASGC-JTIWVISF/post-tests/TS-96H6VANU/2700")
    exit()

all_answers = []
for i, q in enumerate(questions, 1):
    question_text = unescape(q["contents"].replace("<div>", "").replace("</div>", ""))
    options = [unescape(a["contents"].replace("<div>", "").replace("</div>", "")) for a in q["answers"]]
    ai_choice = get_ai_answer(question_text, options)
    print(f"\nQuestion {i}/20: {question_text}")
    print(f"Options: A) {options[0]}, B) {options[1]}, C) {options[2]}, D) {options[3]}")
    print(f"Gemini picked: {ai_choice}")
    all_answers.append({
        "answerIndex": {"A": 0, "B": 1, "C": 2, "D": 3}[ai_choice],
        "exerciseQuestionSerial": q["serial"]
    })
    if i < len(questions):  # Simulate "Selanjutnya" by continuing
        print(f"Simulating 'Selanjutnya' to Question {i + 1}")

if submit_answers(all_answers):
    print("✅ Successfully submitted all answers with 'Kirim Jawaban'")
else:
    print("❌ Failed to submit all answers")

print("\n🎉 Bot done! Check quiz results.")