from fastapi import FastAPI
from pydantic import BaseModel
import re

app = FastAPI(title="Agentic HoneyPot for Scam Detection")

# ------------------------------
# Memory (session based)
# ------------------------------
conversation_memory = {}

# ------------------------------
# Request & Response Models
# ------------------------------
class ScamRequest(BaseModel):
    session_id: str
    message: str

class ScamResponse(BaseModel):
    scam_detected: bool
    agent_reply: str
    extracted_links: list
    extracted_upi: list
    risk_level: str

# ------------------------------
# Utility Functions
# ------------------------------
def detect_scam(message: str) -> bool:
    keywords = ["kyc", "blocked", "verify", "urgent", "click", "link", "account"]
    score = sum(1 for k in keywords if k in message.lower())
    return score >= 2


def agent_reply_logic(history):
    # Simple autonomous agent logic
    if len(history) == 1:
        return "Sir, which bank account is this related to?"
    elif len(history) == 2:
        return "Please resend the link for verification."
    else:
        return "Thank you. Our team will check this."


def extract_links(text: str):
    return re.findall(r'https?://\S+', text)


def extract_upi(text: str):
    return re.findall(r'\b[\w.-]+@[\w.-]+\b', text)


# ------------------------------
# Main API Endpoint
# ------------------------------
@app.post("/scam-event", response_model=ScamResponse)
def scam_event(data: ScamRequest):

    session_id = data.session_id
    message = data.message

    # Initialize memory
    if session_id not in conversation_memory:
        conversation_memory[session_id] = []

    conversation_memory[session_id].append(message)

    # Scam detection
    scam = detect_scam(message)

    # Agent reply
    reply = agent_reply_logic(conversation_memory[session_id])

    # Intelligence extraction
    links = extract_links(message)
    upi_ids = extract_upi(message)

    # Risk level
    if scam and (links or upi_ids):
        risk = "HIGH"
    elif scam:
        risk = "MEDIUM"
    else:
        risk = "LOW"

    return ScamResponse(
        scam_detected=scam,
        agent_reply=reply,
        extracted_links=links,
        extracted_upi=upi_ids,
        risk_level=risk
    )


# ------------------------------
# Root Check
# ------------------------------
@app.get("/")
def root():
    return {"status": "Agentic Scam HoneyPot API Running"}