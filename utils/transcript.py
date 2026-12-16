import re
from youtube_transcript_api import YouTubeTranscriptApi

def extract_video_id(url_or_id: str) -> str:
    """
    Extracts the 11-character YouTube video ID from various URL formats.
    """
    url_or_id = url_or_id.strip()
    
    if len(url_or_id) == 11 and not ("/" in url_or_id or "." in url_or_id):
        return url_or_id
        
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11})", url_or_id)
    if match:
        return match.group(1)
        
    return url_or_id

def extract_youtube_transcript(url_or_id: str):
    """
    Fetches transcript for a given YouTube URL or video ID.
    Returns tuple: (transcript_text, error_message)
    """
    video_id = extract_video_id(url_or_id)
    
    try:
        ytt = YouTubeTranscriptApi()
        
        if hasattr(ytt, 'fetch'):
            fetched = ytt.fetch(video_id)
            raw_data = fetched.to_raw_data()
        elif hasattr(YouTubeTranscriptApi, 'get_transcript'):
            raw_data = YouTubeTranscriptApi.get_transcript(video_id)
        else:
            return None, "Incompatible youtube-transcript-api version installed."

        full_text = " ".join([entry['text'] for entry in raw_data if 'text' in entry])
        return full_text, None

    except Exception as e:
        return None, f"Could not extract YouTube transcript: {str(e)}"

def parse_uploaded_txt(uploaded_file):
    """
    Parses plain text / markdown files uploaded through Streamlit.
    Returns tuple: (transcript_text, error_message)
    """
    try:
        if hasattr(uploaded_file, "read"):
            content = uploaded_file.read().decode("utf-8")
            return content, None
        elif isinstance(uploaded_file, str):
            return uploaded_file, None
        return None, "Invalid file format or empty file."
    except Exception as e:
        return None, f"Error parsing uploaded file: {str(e)}"