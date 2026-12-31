# RepoSense – AI Codebase Question Answering Assistant

RepoSense is a Retrieval-Augmented Generation (RAG) application that allows users to ask questions about public GitHub repositories and receive AI-generated answers based on their source code.

Instead of manually searching through files, users can enter a GitHub repository URL and ask questions about its implementation.

## Features

- **GitHub Repository Loading:** Fetches Python source files from public GitHub repositories.
- **Code Chunking:** Splits source code into smaller sections for efficient retrieval.
- **Embedding Generation:** Converts code chunks into vector embeddings using Sentence Transformers.
- **Vector Search:** Uses FAISS to find code sections relevant to a user's question.
- **AI-Powered Answers:** Uses Gemini to generate answers based on retrieved code.
- **Source References:** Displays relevant file names and line numbers alongside answers.
- **Interactive Q&A:** Allows users to ask multiple questions about an indexed repository.

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Embeddings | Sentence Transformers |
| Vector Database | FAISS |
| LLM | Gemini API |
| Repository Access | GitHub API, Requests |

## How It Works

1. User enters a public GitHub repository URL.
2. RepoSense fetches the repository's Python files.
3. Source code is divided into smaller chunks.
4. Sentence Transformers generates embeddings for each chunk.
5. FAISS stores the embeddings and enables similarity search.
6. The user's question is converted into an embedding.
7. Relevant code chunks are retrieved from FAISS.
8. Gemini generates an answer using the retrieved code as context.
9. The answer is displayed with source file and line references.

## Project Structure

```text
RepoSense/
├── app.py
├── github_loader.py
├── code_processor.py
├── embeddings.py
├── rag.py
├── requirements.txt
├── .env
├── .gitignore
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Setup and Installation

**1. Clone the repository**

```bash
git clone <repository-url>
cd RepoSense
```

**2. Create and activate a virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables**

Create a `.env` file and add your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

**5. Run the application**

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Example Questions

- What does `app.py` do?
- Where is database connectivity handled?
- Explain the authentication implementation.
- Which functions handle API requests?

## Limitations

- Supports public GitHub repositories.
- Initially processes Python source files only.
- Large files and unnecessary directories are skipped.
- Answers depend on the code retrieved from the repository.

## Future Improvements

- Support additional programming languages.
- Improve code retrieval and chunking.
- Add repository-level code summaries.
- Support more advanced code understanding.

---

**RepoSense** – Making GitHub codebases easier to understand with RAG and AI.
