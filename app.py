from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request

# Load GEMINI_API_KEY from .env before the other modules need it
load_dotenv()

from chunker import split_into_chunks
from gemini_client import generate_answer
from github_loader import fetch_python_files, parse_repo_url
from vector_store import build_index, search

app = Flask(__name__)

# The currently loaded repository, kept in memory (one at a time)
repo = {"index": None, "chunks": [], "paths": [], "url": ""}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat")
def chat():
    if repo["index"] is None:
        return redirect("/")
    return render_template("chat.html", url=repo["url"])


@app.route("/index", methods=["POST"])
def index_repository():
    data = request.get_json(silent=True) or {}
    url = data.get("url", "").strip()
    if not url:
        return jsonify(error="Please enter a GitHub repository URL."), 400

    # Forget the previous repository so answers never come from the wrong one
    repo.update(index=None, chunks=[])

    try:
        files = fetch_python_files(url)
        chunks = split_into_chunks(files)
        if not chunks:
            return jsonify(error="No Python code found in this repository."), 400
        owner, name = parse_repo_url(url)
        repo.update(index=build_index(chunks), chunks=chunks,
                    paths=[file["path"] for file in files],
                    url=f"https://github.com/{owner}/{name}")
    except ValueError as error:
        return jsonify(error=str(error)), 400
    except Exception:
        app.logger.exception("Indexing failed")
        return jsonify(error="Could not index the repository."), 500

    return jsonify(files=len(files), chunks=len(chunks))


@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()
    if not question:
        return jsonify(error="Please enter a question."), 400
    if repo["index"] is None:
        return jsonify(error="Load a repository first."), 400

    try:
        matches = search(repo["index"], repo["chunks"], question, k=8)
        answer = generate_answer(question, matches, repo["paths"])
    except Exception as error:
        app.logger.exception("Question failed")
        messages = {
            400: "Gemini rejected the request. Check your API key.",
            403: "Gemini denied access. Check your API key.",
            404: "The Gemini model was not found.",
            429: "Usage limit reached. Please wait a minute and try again.",
            503: "Gemini is busy right now. Please try again shortly.",
        }
        message = messages.get(getattr(error, "code", None),
                               "Something went wrong. Check the terminal for details.")
        return jsonify(error=message), 500

    sources = [
        {"path": c["path"], "start_line": c["start_line"], "end_line": c["end_line"]}
        for c in matches
    ]
    return jsonify(answer=answer, sources=sources)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
