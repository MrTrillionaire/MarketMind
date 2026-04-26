import os, json
from langchain_groq import ChatGroq
from dotenv import load_dotenv
load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.1,
    max_tokens=600,
)

def safe_parse_json(content: str) -> dict:
    content = content.strip()
    if content.startswith("```"):
        for part in content.split("```"):
            part = part.strip()
            if part.startswith("json"):
                part = part[4:].strip()
            if part.startswith("{"):
                content = part
                break
    try:
        return json.loads(content.strip())
    except Exception:
        start = content.find("{")
        end   = content.rfind("}") + 1
        if start != -1 and end > start:
            try: return json.loads(content[start:end])
            except: pass
        return {"signal": "NEUTRAL", "confidence": 0.3, "summary": "parse error"}
