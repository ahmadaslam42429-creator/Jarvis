import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from google import genai

app = FastAPI(title="Mark LV8 Mobile HUD")
ACCESS_PIN = os.environ.get("JARVIS_PIN", "1234")

class ChatReq(BaseModel):
    pin: str
    message: str
    swarm: bool = False

@app.get("/", response_class=HTMLResponse)
def home():
    return (Path(__file__).parent / "index.html").read_text()

@app.post("/api/chat")
def chat(req: ChatReq):
    if req.pin != ACCESS_PIN:
        raise HTTPException(401, "Invalid Access PIN")
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise HTTPException(500, "GEMINI_API_KEY missing on server.")
    c = genai.Client(api_key=key)
    m = "gemini-2.5-flash"
    if req.swarm:
        bp = c.models.generate_content(model=m, contents=f"ARCHITECT: Concise plan for:\n{req.message}").text or ""
        code = c.models.generate_content(model=m, contents=f"CODER: Implement plan:\n{bp}").text or ""
        final = c.models.generate_content(model=m, contents=f"AUDITOR: Verify & finalize:\n{code}").text or code
        return {"reply": final}
    resp = c.models.generate_content(model=m, contents=f"You are JARVIS (Mark LV8). Reply crisply:\n{req.message}")
    return {"reply": resp.text or "No response."}
