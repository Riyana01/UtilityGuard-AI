"""
Configuration module for UtilityGuard AI.
Stores default credentials, system constants, and legal disclaimers.
"""
import os
try:
    from dotenv import load_dotenv
    load_dotenv(override=False)
except ImportError:
    pass

# Default API Keys provided by user
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# AI Model Configuration
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# System Thresholds
DEFAULT_DISCREPANCY_THRESHOLD_PCT = 5.0  # 5% variance triggers warning
CRITICAL_DISCREPANCY_THRESHOLD_PCT = 15.0  # 15% variance triggers severe flag

# Multi-Agent / LangGraph Settings
MAX_AGENT_ITERATIONS = 10
MAX_AGENT_RETRIES = 2
OCR_CONFIDENCE_THRESHOLD = 75.0
API_TIMEOUT_SECONDS = 30.0
TAVILY_TIMEOUT_SECONDS = 12.0
UTILITYGUARD_DB_PATH = os.getenv("UTILITYGUARD_DB_PATH", "utilityguard_audit.db")

# Mandatory Legal & Audit Disclaimer (Per Master Prompt)
DISCLAIMER_TEXT = (
    "DISCLAIMER: UtilityGuard AI is an educational verification assistant developed for a hackathon. "
    "It identifies possible discrepancies and anomalies for consumer awareness. "
    "It is NOT an official government auditor, legal determination, or proof of billing error. "
    "Tariff rates used are sample estimates and MUST be verified with your regional electricity/water utility board."
)

TAMIL_DISCLAIMER_TEXT = (
    "மறுப்பு: UtilityGuard AI என்பது நுகர்வோர் விழிப்புணர்வுக்காக உருவாக்கப்பட்ட சரிபார்ப்பு உதவி அமைப்பாகும். "
    "இது மின்சார வாரியத்தின் உத்தியோகபூர்வ தீர்ப்பு அல்லது சட்டப்பூர்வ சான்று அல்ல. "
    "இங்கு பயன்படுத்தப்படும் கட்டண விகிதங்கள் மாதிரி அளவீடுகள் மட்டுமே; உண்மையான கட்டண விவரங்களை உங்கள் மின்சார வாரியத்திடம் சரிபார்க்கவும்."
)
