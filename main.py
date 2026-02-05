"""
App workflow:
- On function record_voice() run, record audio and store it under recordings/recording_{now()}.mp3 
- On function transcribe_voice() run, transcribe audio and store it under transcriptions/transcription_audio_{now()}.txt
- On function get_intent() run, get intent from transcriptions/transcription_audio_{now()}.txt and update personal_assistant.md
- Use personal_assistant.md to remember stuff for the user.
"""
import os
import datetime
import sounddevice as sd
from scipy.io.wavfile import write
from loguru import logger
from groq import Groq
from tenacity import retry, stop_after_attempt, wait_fixed
from langchain_google_genai import ChatGoogleGenerativeAI

from dotenv import load_dotenv
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Create required directories if they don't exist
os.makedirs('recordings', exist_ok=True)
os.makedirs('transcriptions', exist_ok=True)
os.makedirs('notes', exist_ok=True)

def now():
    """Return current timestamp for unique filenames"""
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

def record_voice(sampling_frequency=16000, duration=10, channels=1):
    """Record voice and save to recordings/"""
    filename = f"recordings/recording_{now()}.wav"
    logger.info("Recording for %d seconds..." % duration)
    recording = sd.rec(int(duration * sampling_frequency), 
                    samplerate=sampling_frequency, channels=channels)
    # Record audio for the given number of seconds
    sd.wait()
    logger.info("Recording complete.")
    # This will convert the NumPy array to an audio
    # file with the given sampling frequency
    write(filename, sampling_frequency, recording)
    logger.debug(f"Audio recorded and saved as {filename}")
    return filename

@retry(stop=stop_after_attempt(3), wait=wait_fixed(20))
def transcribe_voice(audio_path, whisper_client):
    """Transcribe voice recording using Whisper and save to transcriptions/"""
    with open(audio_path, 'rb') as audio_file:
        # Create a transcription of the audio file
        transcription = whisper_client.audio.transcriptions.create(
            file=(audio_path, audio_file.read()), # Required audio file
            model="distil-whisper-large-v3-en", # Required model to use for transcription
            response_format="text",
            prompt="Act like my indian personal assistant, with 10 years of experience.\nThis is the audio sent by the user.",
            temperature=0.0
        )
        # Print the transcription text
        logger.debug(f"Transcription: {transcription}")

    transcript_filename = f"transcriptions/transcription_{audio_path.split('/')[-1].replace('.wav', '')}.txt"
    with open(transcript_filename, 'w') as transcript_file:
        transcript_file.write(transcription)
    logger.debug(f"Transcription saved as {transcript_filename}")
    return transcript_filename

# TODO: Add router to handle different intents - remember, remind, web search, summarize, etc.
@retry(stop=stop_after_attempt(3), wait=wait_fixed(20))
def get_intent(transcription_path, llm):
    """Extract intent from summary and update personal assistant file"""
    with open(transcription_path, 'r') as transcription_file:
        transcription = transcription_file.read()
    
    # Example prompt for intent detection (can be tailored as needed)
    prompt = f"Act like my personal assistant, with 10 years of experience.\nExtract any intent or action items from the voice transcription. \
This intent will be repeated to the user to confirm, so make sure it is concise. \
Do not repeat any content from the transcription. If there are no actionable intent to the transcription, you should try to respond with what is the user trying to say/do. \
Do not try to take/suggest any action yourself. \
Use second person pronouns to refer to the user. \
If unable to detect any transcription or intent is not actionable, respond with a blank string: '' \
\nTranscription: \
\n\n{transcription}" 
    
    response = llm.invoke(prompt)
    intent = response.content.strip()
    if intent:
        assistant_file = f"notes/personal_assistant_notes.md"
        with open(assistant_file, 'a+') as assistant:
            assistant.write(f"\n---\n")
            assistant.write(f"{intent} (added from {transcript_path.split('/')[-1].replace('.txt', '').split('_')[-1]})")
        
        logger.debug(f"Intent '{intent}' added to personal_assistant.md")
    else:
        logger.warning("Unable to detect intent from transcription.")
    return True

def format_transcripts_as_markdown(llm):
    with open(f"notes/personal_assistant_notes.md", 'r') as assistant:
        assistant_content = assistant.read()

    prompt = f"Today is {now()}. You are a virtual personal assistant with 10 years of experience. \
You will be given some actionable intents/memories and your task is to format the whole thing into a standalone markdown file. \
Since you are a personal assistant, the markdown document should help the user remember things they have to do/have asked you to remember forever. \
Use dates, concise, professional language, and second person pronouns to refer to the user. \
ALWAYS ignore ambiguous, unintelligble, unclear content from the transcription. \
Organize the content cohesively (most important stuff at the top). \
Use separators, bullet points, and sub-headings to make the document easy to read. \
No preamble or postamble needed, ONLY the markdown file to be sent to the user. \
It is possible that the user follows up on the intents/memories, so make sure to update/add the existing content accordingly. \
The user may also want to delete some content from your memory. In that case, your report should not include that content AT ALL. \
\n\nTranscribed actionable intents/memories: \
\n{assistant_content}"
    response = llm.invoke(prompt)
    
    logger.debug(f"Formatted transcripts as markdown: {response.content}")
    report_filename = f"notes/personal_assistant_report_{datetime.datetime.today()}.md"
    with open(report_filename, 'w+') as assistant:
        assistant.write(response.content)
    return True

if __name__ == "__main__":
    whisper_client = Groq()
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash-002", temperature=0.0)
    # Record voice
    audio_path = record_voice()
    # Transcribe voice
    transcript_path = transcribe_voice(audio_path, whisper_client)
    # Get intent from summary
    assert get_intent(transcript_path, llm)
    assert format_transcripts_as_markdown(llm)