import streamlit as st
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re
import os
import json
from dotenv import load_dotenv
import google.generativeai as genai

SCRAPE_TIMEOUT = 10
GEMINI_MODEL = "gemini-2.5-flash"
KB_FILE = "knowledge_base.json"
MEMORY_FILE = "chat_memory.json"

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error("`.env` file mein `GEMINI_API_KEY=...` daalo!")
    st.info("Get your key: https://aistudio.google.com/app/apikey")
    st.stop()

genai.configure(api_key=api_key)

def clean_text(text):
    return re.sub(r'\s+', ' ', text).strip() if text else ""

def scrape_website(name, url):
    if not url.startswith("http"):
        url = "https://" + url
    url = url.rstrip("/")

    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, timeout=SCRAPE_TIMEOUT, headers=headers)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, 'html.parser')

        
        desc = ""
        meta = soup.find("meta", {"name": re.compile("description", re.I)})
        if meta and (content := meta.get("content")):
            desc = clean_text(content)
        else:
            for p in soup.find_all("p"):
                txt = clean_text(p.get_text())
                if txt and 30 < len(txt) < 500:
                    desc = txt
                    break
            if not desc:
                desc = f"Welcome to {name}!"

        
        logo = None
        for sel in [
            "img[alt*='logo' i]", ".logo img", "header img",
            'link[rel="icon"]', 'link[rel="shortcut icon"]',
            'meta[property="og:image"]'
        ]:
            tag = soup.select_one(sel)
            if tag:
                src = tag.get("src") or tag.get("href") or tag.get("content")
                if src:
                    logo = urljoin(url, src)
                    break

        
        body = soup.find("body")
        context = clean_text(body.get_text())[:4000] if body else f"{name} website."

        
        full_text = clean_text(soup.get_text())[:15000]

        return {
            "name": name,
            "website": url,
            "description": desc[:300] + "..." if len(desc) > 300 else desc,
            "logo": logo,
            "context": context,
            "full_text": full_text
        }

    except Exception as e:
        st.warning(f"Website load nahi hui: {str(e)}")
        return {
            "name": name,
            "website": url,
            "description": f"Welcome to {name}!",
            "logo": None,
            "context": f"{name} is at {url}.",
            "full_text": ""
        }


def load_json_file(file):
    if os.path.exists(file):
        try:
            with open(file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_json_file(file, data):
    try:
        with open(file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        st.error(f"File save error: {e}")


def ask_gemini(question, company_data, memory_list):
    memory_context = "\n".join([f"User: {m['user']}\nAssistant: {m['assistant']}" for m in memory_list[-5:]])

    prompt = f"""
You are the official chatbot for **{company_data['name']}**.
Website: {company_data['website']}
About: {company_data['description']}

Past Conversation:
{memory_context}

Use website context if needed.
Answer naturally in English (match user style).
Keep response short (1–3 lines).

Website Context:
{company_data['context'][:3000]}

User: {question}
Assistant:
"""

    try:
        model = genai.GenerativeModel(GEMINI_MODEL)
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Error: {str(e)[:100]}... Try again!"

def main():
    st.set_page_config(page_title="Company Bot", layout="centered")
    st.title("🧠Multi Personalized Chatbot")
    st.caption("Stores full website data + chat memory (Gemini 2.5 Flash) ⚡")

    
    if "knowledge_base" not in st.session_state:
        st.session_state.knowledge_base = load_json_file(KB_FILE)
    if "memory" not in st.session_state:
        st.session_state.memory = load_json_file(MEMORY_FILE)
    if "current_company" not in st.session_state:
        st.session_state.current_company = None

    
    st.subheader("➕ Add Company to Knowledge Base")
    with st.form("add_company"):
        col1, col2 = st.columns(2)
        name = col1.text_input("Company Name", placeholder="Company Name")
        website = col2.text_input("Website", placeholder="Company Website URL")
        add = st.form_submit_button("Add / Update")

        if add and name and website:
            with st.spinner(f"Scraping full website data for {name}..."):
                data = scrape_website(name, website)
                st.session_state.knowledge_base[name] = data
                save_json_file(KB_FILE, st.session_state.knowledge_base)
                st.success(f"✅ {name} added with full website data!")

    
    if st.session_state.knowledge_base:
        st.subheader("💬 Choose Company to Chat With")
        company_list = list(st.session_state.knowledge_base.keys())
        selected = st.selectbox("Select Company", company_list)

        if selected:
            st.session_state.current_company = st.session_state.knowledge_base[selected]
            c = st.session_state.current_company

            
            if selected not in st.session_state.memory:
                st.session_state.memory[selected] = []

            st.markdown(f"### 🤖 {c['name']} Assistant")
            if c["logo"]:
                st.image(c["logo"], width=60)
            st.caption(c["description"])

           
            for m in st.session_state.memory[selected]:
                with st.chat_message("user"):
                    st.markdown(m["user"])
                with st.chat_message("assistant"):
                    st.markdown(m["assistant"])

            
            if prompt := st.chat_input("Type your message..."):
                with st.chat_message("user"):
                    st.markdown(prompt)

                with st.chat_message("assistant"):
                    with st.spinner("Thinking..."):
                        reply = ask_gemini(prompt, c, st.session_state.memory[selected])
                    st.markdown(reply)

                
                st.session_state.memory[selected].append({
                    "user": prompt,
                    "assistant": reply
                })
                save_json_file(MEMORY_FILE, st.session_state.memory)

            
            if st.button("🧹 Clear Chat"):
                st.session_state.memory[selected] = []
                save_json_file(MEMORY_FILE, st.session_state.memory)
                st.rerun() 

    else:
        st.info("First add a company to the knowledge base.")

if __name__ == "__main__":
    main()
