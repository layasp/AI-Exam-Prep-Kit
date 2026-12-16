# AI Exam Prep Kit

Turn a lecture transcript into structured study notes, exam and viva questions, and a transcript-grounded Q&A chat. The app is built with Streamlit and uses Google Gemini for generation and embeddings.

## Features

- Get a transcript from a YouTube video when captions are available.
- Upload a `.txt` transcript or paste transcript text directly.
- Generate an executive summary, detailed notes, key terms, and five likely exam or viva questions.
- Ask follow-up questions using retrieval-augmented generation (RAG) over the transcript.
- Download the generated study kit as a Markdown file.

## Requirements

- Python 3
- A Google Gemini API key
- A YouTube video with an accessible transcript if using the YouTube input

## Setup

1. Clone the repository and enter its folder:

   ```bash
   git clone https://github.com/layasp/AI-Exam-Prep-Kit.git
   cd AI-Exam-Prep-Kit
   ```

2. Create and activate a virtual environment:

   **Windows PowerShell**

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS/Linux**

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. Install the project dependencies:

   ```bash
   python -m pip install -r requirements.txt langchain-text-splitters langchain-chroma langchain-google-genai google-genai
   ```

   The additional packages are needed by the app's transcript indexing and Gemini integrations.

4. Create a `.env` file in the project folder and add your API key:

   ```env
   GEMINI_API_KEY=your_google_gemini_api_key
   ```

   Keep this key private. Do not commit `.env` to Git.

## Run

Start the Streamlit app from the project folder:

```bash
streamlit run app.py
```

Open the local URL printed in the terminal. Choose a YouTube video or provide transcript text, then select **Generate Complete Exam Prep Kit**. Once generation finishes, use the chat section to ask questions about the transcript.

## How it works

1. The app obtains transcript text from YouTube, an uploaded `.txt` file, or pasted text.
2. Gemini generates the study kit in Markdown.
3. The transcript is split into chunks, embedded, and indexed in an in-memory Chroma vector store.
4. For each chat question, the app retrieves relevant transcript chunks and asks Gemini to answer using that context.

The vector store and chat history are held in the Streamlit session; they are not configured for persistent storage.

## Project structure

```text
.
├── app.py
├── requirements.txt
└── utils/
    ├── llm.py
    └── transcript.py
```
