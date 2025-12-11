import streamlit as st
import requests
from bs4 import BeautifulSoup
import ollama
from langchain_ollama import ChatOllama
import json
from datetime import datetime
import re

# Page configuration
st.set_page_config(
    page_title="AI Web Scraper",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state
if 'scraping_history' not in st.session_state:
    st.session_state.scraping_history = []
if 'dom_content' not in st.session_state:
    st.session_state.dom_content = ""
if 'ollama_status' not in st.session_state:
    st.session_state.ollama_status = None

# Helper Functions
def check_ollama_status():
    """Check if Ollama is installed and running"""
    try:
        models = ollama.list()
        return True, f"✅ Ollama is running! Available models: {len(models.get('models', []))}"
    except Exception as e:
        return False, f"❌ Ollama is not running or not installed. Error: {str(e)}"

def fetch_webpage(url):
    """Fetch and parse webpage content"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text and clean it
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return soup, text, None
    
    except requests.exceptions.RequestException as e:
        return None, None, f"Error fetching URL: {str(e)}"

def clean_dom_for_llm(soup, max_length=15000):
    """Clean and truncate DOM content for LLM processing"""
    # Get main content
    text = soup.get_text()
    
    # Clean extra whitespace
    text = re.sub(r'\n\s*\n', '\n\n', text)
    text = re.sub(r' +', ' ', text)
    
    # Truncate if too long
    if len(text) > max_length:
        text = text[:max_length] + "\n... (content truncated)"
    
    return text

def scrape_with_ollama(dom_content, prompt, model="llama3.2"):
    """Use Ollama to extract information based on prompt"""
    try:
        llm = ChatOllama(model=model, temperature=0)
        
        system_prompt = """You are a web scraping assistant. Extract the requested information from the webpage content provided.
        Return the results in a clean, structured format (preferably JSON when applicable).
        Be precise and only extract what is requested."""
        
        full_prompt = f"""Webpage Content:
{dom_content}

User Request: {prompt}

Please extract the requested information and format it clearly."""
        
        response = llm.invoke([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": full_prompt}
        ])
        
        return response.content, None
    except Exception as e:
        return None, f"Error during Ollama processing: {str(e)}"

# UI Header
st.title("🤖 AI-Powered Web Scraper")
st.markdown("Extract data from any website using natural language with Ollama")

# Split screen between settings and main content area
settings, content = st.columns([1,4], gap="large")

with settings:
    st.subheader("⚙️ Settings")
    
    # Ollama status check
    st.markdown("##### Ollama Status")
    if st.button("🔍 Check Ollama Status", use_container_width=True):
        status, message = check_ollama_status()
        st.session_state.ollama_status = (status, message)
    
    if st.session_state.ollama_status:
        status, message = st.session_state.ollama_status
        if status:
            st.success(message)
        else:
            st.error(message)
            st.info("💡 Install Ollama from https://ollama.ai")
    
    
    # Model selection
    st.markdown("##### Model Selection")
    try:
        models = ollama.list()
        model_names = [m['name'] for m in models.get('models', [])]
        if model_names:
            selected_model = st.selectbox("Choose Model", model_names)
        else:
            st.warning("No models found. Pull a model first!")
            selected_model = "llama3.2"
    except:
        selected_model = st.text_input("Model name", value="llama3.2")
    
    st.divider()
    
    # Advanced options
    st.markdown("##### Advanced Options")
    max_dom_length = st.slider("Max DOM Length", 5000, 30000, 15000, 1000)
    show_dom = st.checkbox("Show DOM Preview", value=True)

with content:
    col1, col2 = st.columns([1,1])

    with col1:
        st.subheader("📥 Input")
        
        # URL Input
        url = st.text_input("🌐 Website URL", placeholder="https://example.com")
        
        # Extraction prompt
        extraction_prompt = st.text_area(
            "📝 Extraction Prompt",
            placeholder="Examples: \n- Extract all product names and their prices \n- Find all email addresses on the page",
            height=140
        )
        
        # Action button
        scrape_button = st.button("🚀 Scrape & Extract", type="primary", use_container_width=True)

    with col2:
        st.subheader("📤 Output")
        output_container = st.container()



# Processing
if scrape_button:
    st.divider()
    st.subheader("🗒️ Logs")
    if not url:
        st.error("⚠️ Please enter a URL")
    elif not extraction_prompt:
        st.error("⚠️ Please enter an extraction prompt")
    else:
        with st.spinner("🔄 Fetching webpage..."):
            soup, dom_text, error = fetch_webpage(url)
        
        if error:
            st.error(error)
        else:
            st.success("✅ Webpage fetched successfully!")
            
            # Clean DOM
            cleaned_dom = clean_dom_for_llm(soup, max_dom_length)
            st.session_state.dom_content = cleaned_dom
            
            # Show DOM preview if enabled
            if show_dom:
                with st.expander("DOM Preview"):
                    st.text_area("Content Preview", cleaned_dom[:2000] + "...", height=200)
            
            with st.spinner(f"🤖 Processing with {selected_model}..."):
                result, error = scrape_with_ollama(cleaned_dom, extraction_prompt, selected_model)
            
            if error:
                st.error(error)
            else:
                with output_container:
                    st.success("✅ Extraction complete!")
                    
                    # Display result
                    st.markdown("**Extracted Data:**")
                    st.code(result, language="json" if result.strip().startswith("{") or result.strip().startswith("[") else "text")
                    
                    # Download button
                    st.download_button(
                        label="💾 Download Result",
                        data=result,
                        file_name=f"scraped_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                        mime="text/plain"
                    )
                
                # Save to history
                st.session_state.scraping_history.append({
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'url': url,
                    'prompt': extraction_prompt,
                    'result': result
                })

# History section
if st.session_state.scraping_history:
    st.subheader("📜 Scraping History")
    
    for idx, item in enumerate(reversed(st.session_state.scraping_history[-5:])):
        with st.expander(f"{item['timestamp']} - {item['url'][:50]}..."):
            st.markdown(f"**URL:** {item['url']}")
            st.markdown(f"**Prompt:** {item['prompt']}")
            st.markdown("**Result:**")
            st.code(item['result'][:500] + "..." if len(item['result']) > 500 else item['result'])
    
    if st.button("🗑️ Clear History"):
        st.session_state.scraping_history = []
        st.rerun()

# Footer
st.markdown("""
<div style='text-align: center; color: #666; padding: 20px;'>
    <p>💡 <strong>Tips:</strong> Be specific in your prompts for better results </p>
</div>
""", unsafe_allow_html=True)