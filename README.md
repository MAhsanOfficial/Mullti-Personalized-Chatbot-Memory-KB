# 🧠 Full Knowledge Base + Memory Chatbot

A Streamlit-based multi-company chatbot using **Google Gemini 2.5 Flash** that scrapes company websites, stores full website data, and maintains persistent chat memory per company.

---

## 🚀 Features

### 1. Multi-Company Support
- Add multiple companies to the knowledge base.
- Each company has its own metadata and full website content.

### 2. Website Scraping
- Scrapes homepage content automatically.
- Extracts:
  - Description (`<meta name="description">` or first suitable paragraph)
  - Logo (`img`, `link rel="icon"`, `og:image`, etc.)
  - Body text (used for context and full knowledge base)
- Cleans and stores text for better chatbot responses.

### 3. Full Knowledge Base Storage
- All scraped data is saved in **`knowledge_base.json`**.
- Includes:
  - `name`: Company name
  - `website`: URL
  - `description`: Short description
  - `logo`: Logo URL
  - `context`: Short summary from website body
  - `full_text`: Full scraped text (up to 15k chars)

### 4. Persistent Chat Memory
- Chat history is saved **per company** in **`chat_memory.json`**.
- Last 5 exchanges are used as context for Gemini responses.
- Chat memory persists across app reloads.

### 5. Gemini 2.5 Flash Integration
- Uses Google Gemini API to generate context-aware answers.
- Includes:
  - Company description
  - Website context
  - Full knowledge base text
  - Recent conversation memory

### 6. Streamlit UI
- Add or update companies using a simple form.
- Select a company to start chatting.
- Chat interface supports user and assistant messages.
- Shows company logo and description.
- Clear Chat button resets conversation for a company.

### 7. Persistent Storage
- Knowledge base and memory stored as JSON files:
  - `knowledge_base.json`
  - `chat_memory.json`
- Allows offline context and faster response for known companies.

### 8. Error Handling
- Gracefully handles website load failures.
- Provides default descriptions if scraping fails.
- Displays warnings in Streamlit interface.

### 9. Future-Ready
- Can be extended to:
  - Delete companies from knowledge base
  - Deep scrape multiple pages
  - Auto-summarize memory to prevent large JSON files

---

## 🗂️ File Structure

