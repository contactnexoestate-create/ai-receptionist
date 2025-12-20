import os
import sqlite3
from datetime import datetime

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from openai import OpenAI

# ================== CONFIG ==================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
BUSINESS_NAME = os.getenv("BUSINESS_NAME", "Demo Business")
BOOKING_URL = os.getenv("BOOKING_URL", "")
ADMIN_USER = os.getenv("ADMIN_USER", "admin")
ADMIN_PASS = os.getenv("ADMIN_PASS", "password")

# Create OpenAI client lazily-safe (but still fine at import time)
client = OpenAI(api_key=OPENAI_API_KEY)

# ================== APP ==================
app = FastAPI()

# Static + templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# ================== DATABASE ==================
os.makedirs("app/data", exist_ok=True)
conn = sqlite3.connect("app/data/leads.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        service TEXT,
        contact TEXT,
        created TEXT
    )
    """
)
conn.commit()

# ================== MODELS ==================
class ChatRequest(BaseModel):
    message: str


# ================== ROUTES ==================
@app.get("/", response_class=HTMLResponse)
def home():
    return "<h2>AI Receptionist is running</h2>"


@app.get("/demo", response_class=HTMLResponse)
def demo(request: Request):
    # Requires app/templates/demo.html to exist
    return templates.TemplateResponse("demo.html", {"request": request})


@app.post("/chat")
def chat(req: ChatRequest):
    if not OPENAI_API_KEY:
        raise HTTPException(status_code=500, detail="Missing OPENAI_API_KEY in environment variables")

    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    f"You are a friendly receptionist for {BUSINESS_NAME}. "
                    "Answer questions briefly, be helpful, and when appropriate guide the user to booking. "
                    "If booking_url is empty, ask for their contact info and what service they want."
                ),
            },
            {"role": "user", "content": req.message},
        ],
    )

    reply = completion.choices[0].message.content or ""
    return {"reply": reply, "booking_url": BOOKING_URL}


@app.post("/lead")
def lead(data: dict):
    cursor.execute(
        "INSERT INTO leads (name, service, contact, created) VALUES (?, ?, ?, ?)",
        (
            data.get("name", ""),
            data.get("service", ""),
            data.get("contact", ""),
            datetime.utcnow().isoformat(),
        ),
    )
    conn.commit()
    return {"status": "saved"}


@app.get("/admin", response_class=HTMLResponse)
def admin(request: Request):
    # Simple basic auth-like check via header (minimal demo protection)
    auth = request.headers.get("Authorization", "")
    if ADMIN_USER + ":" + ADMIN_PASS not in auth:
        raise HTTPException(status_code=401, detail="Unauthorized")

    cursor.execute("SELECT * FROM leads ORDER BY id DESC")
    rows = cursor.fetchall()
    return templates.TemplateResponse("admin.html", {"request": request, "rows": rows})
