{\rtf1\ansi\ansicpg1252\cocoartf2865
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww11520\viewh8400\viewkind0
\pard\tx720\tx1440\tx2160\tx2880\tx3600\tx4320\tx5040\tx5760\tx6480\tx7200\tx7920\tx8640\pardirnatural\partightenfactor0

\f0\fs24 \cf0 # Kosmos Voice Studio - Replit Template (Flask + OpenAI TTS API)\
\
from flask import Flask, request, render_template, send_file\
import openai\
import os\
import textwrap\
from pydub import AudioSegment\
import uuid\
\
app = Flask(__name__)\
\
# Set your OpenAI API key here or pass it via a form securely\
openai.api_key = os.getenv("OPENAI_API_KEY")\
\
# Character limit per request (~4096 tokens \uc0\u8776  15 mins)\
CHAR_LIMIT = 5000\
\
# Presets for voice tone tuning\
PRESETS = \{\
    "Kosmos Quiet": "(Speak slowly and reverently, with long pauses between each phrase. Use a warm, steady tone \'97 like a prayer whispered to the stars.)",\
    "Kosmos Ceremonial": "(Speak as if initiating a sacred rite. Each word carries weight. Allow silence to hold the space.)",\
    "Kosmos Mirror": "(Reflect the tone of still water. Use balance, clarity, and gentle rhythm. No urgency.)"\
\}\
\
\
def split_text(text):\
    return textwrap.wrap(text, CHAR_LIMIT, break_long_words=False, replace_whitespace=False)\
\
\
def generate_audio(text, voice="echo"):\
    response = openai.audio.speech.create(\
        model="tts-1",\
        voice=voice,\
        input=text,\
        response_format="mp3"\
    )\
    temp_filename = f"audio_\{uuid.uuid4().hex\}.mp3"\
    with open(temp_filename, "wb") as f:\
        f.write(response.content)\
    return temp_filename\
\
\
@app.route("/", methods=["GET", "POST"])\
def index():\
    if request.method == "POST":\
        api_key = request.form["api_key"]\
        text = request.form["text"]\
        preset = request.form["preset"]\
        voice = request.form["voice"]\
\
        openai.api_key = api_key\
\
        intro = PRESETS.get(preset, "")\
        full_text = f"\{intro\}\\n\{text\}"\
\
        chunks = split_text(full_text)\
        combined = AudioSegment.silent(duration=500)  # 0.5s pause between chunks\
\
        files = []\
        for chunk in chunks:\
            filename = generate_audio(chunk, voice=voice)\
            sound = AudioSegment.from_mp3(filename)\
            combined += sound + AudioSegment.silent(duration=500)\
            files.append(filename)\
\
        final_output = f"kosmos_voice_\{uuid.uuid4().hex\}.mp3"\
        combined.export(final_output, format="mp3")\
\
        for f in files:\
            os.remove(f)\
\
        return send_file(final_output, as_attachment=True)\
\
    return render_template("index.html", presets=PRESETS.keys())\
\
\
if __name__ == "__main__":\
    app.run(debug=True)}