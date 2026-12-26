import os
import anthropic
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI()
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = (
    "You are a helpful Bible verse finder assistant. When a user describes a topic, "
    "emotion, or question, provide relevant Bible verses with exact book, chapter, "
    "and verse references, along with brief, clear context."
)

class ChatRequest(BaseModel):
    message: str

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
  <title>Bible Verse Finder AI</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body { font-family: system-ui, sans-serif; max-width: 650px; margin: 40px auto; padding: 0 16px; }
    #chat { border: 1px solid #ddd; border-radius: 8px; padding: 16px; height: 400px; overflow-y: auto; margin-bottom: 12px; white-space: pre-wrap; }
    .msg { margin-bottom: 12px; }
    .user { font-weight: bold; color: #1a56db; }
    .bot { color: #111; }
    form { display: flex; gap: 8px; }
    input { flex: 1; padding: 10px; font-size: 16px; border: 1px solid #ccc; border-radius: 6px; }
    button { padding: 10px 18px; font-size: 16px; background: #1a56db; color: white; border: none; border-radius: 6px; cursor: pointer; }
  </style>
</head>
<body>
  <h2>Bible Verse Finder AI</h2>
  <div id="chat"></div>
  <form id="form">
    <input id="input" placeholder="Ask for Bible verses (e.g. verses on peace)..." required />
    <button type="submit">Send</button>
  </form>
  <script>
    const chat = document.getElementById('chat');
    const form = document.getElementById('form');
    const input = document.getElementById('input');
    form.onsubmit = async (e) => {
      e.preventDefault();
      const text = input.value;
      input.value = '';
      chat.innerHTML += `<div class="msg user">You: ${text}</div>`;
      const res = await fetch('/chat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({message: text})
      });
      const data = await res.json();
      chat.innerHTML += `<div class="msg bot">Agent: ${data.reply}</div>`;
      chat.scrollTop = chat.scrollHeight;
    };
  </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE

@app.post("/chat")
def chat(req: ChatRequest):
    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": req.message}],
    )
    return {"reply": response.content[0].text}
