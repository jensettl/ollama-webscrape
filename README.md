
# AI Web Scraper

A Streamlit-based web scraping application powered by Ollama that uses natural language prompts to extract data from websites.

## Features

- 🤖 **AI-Powered Extraction** - Use natural language to request data from webpages
- 🦙 **Local LLM Processing** - Runs entirely with Ollama (no cloud API required)
- 📋 **DOM Parsing** - Intelligent webpage content extraction and cleaning
- ⚙️ **Model Selection** - Choose from any Ollama model to compare models

## Requirements

- Python 3.14
- [Ollama](https://ollama.ai) installed and running
- At least one Ollama model (e.g., `llama3.2`)

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd ollama-webscrape

# Install dependencies
uv sync

# Install Ollama
# Visit https://ollama.ai and download for your OS
```

## Usage

```bash
uv run streamlit run ollama_webscraper.py
```

Then open your browser to `http://localhost:8501`

## How It Works

1. Enter a website URL
2. Describe what data you want to extract (e.g., "Extract all product names and prices")
3. Click "Scrape & Extract"
4. The app fetches the webpage, cleans the content, and uses Ollama to intelligently extract the requested information

## Configuration

- **Max DOM Length** - Adjust maximum content size for processing (default: 15,000 characters)
- **Model Selection** - Choose your preferred Ollama model
- **DOM Preview** - Toggle to see page content before processing
