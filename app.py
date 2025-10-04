import streamlit as st
import youtube_dl
import requests
from bs4 import BeautifulSoup
from googletrans import Translator
from gtts import gTTS
import os

st.set_page_config(page_title="YouTube Subtitle Translator & Voice", layout="wide")

st.title("🎬 YouTube Subtitle Translator & Voice")
st.write("Paste any YouTube video link (with subtitles/CC enabled) and listen in Hindi/Urdu.")

# Input
url = st.text_input("🔗 Enter YouTube Video URL:")

# Language selector
lang_choice = st.selectbox("🌍 Choose Target Language", ["ur", "hi"])

if st.button("🎯 Process Video"):
    if not url:
        st.warning("⚠️ Please enter a YouTube link")
    else:
        try:
            # Fetch subtitles via youtube_dl
            ydl_opts = {
                'writesubtitles': True,
                'writeautomaticsub': True,
                'subtitleslangs': ['en'],
                'skip_download': True,
                'quiet': True,
                'outtmpl': 'subtitle'
            }

            with youtube_dl.YoutubeDL(ydl_opts) as ydl:
                info_dict = ydl.extract_info(url, download=False)
                st.success(f"📺 Video Title: {info_dict.get('title', 'Unknown')}")

            # Download transcript manually (youtube captions page)
            video_id = url.split("v=")[-1]
            captions_url = f"https://video.google.com/timedtext?lang=en&v={video_id}"
            r = requests.get(captions_url)

            if r.status_code != 200 or not r.text:
                st.error("❌ No subtitles found for this video")
            else:
                soup = BeautifulSoup(r.text, "xml")
                transcript = " ".join([t.text for t in soup.find_all("text")])
                st.subheader("📄 Original Transcript (English)")
                st.write(transcript[:1000] + "...")

                # Translate
                translator = Translator()
                translated_text = translator.translate(transcript, dest=lang_choice).text

                st.subheader("🌐 Translated Transcript")
                st.write(translated_text[:1000] + "...")

                # Convert to speech
                tts = gTTS(translated_text, lang=lang_choice)
                audio_file = "output.mp3"
                tts.save(audio_file)

                st.audio(audio_file, format="audio/mp3")
                st.success("✅ Audio generated successfully!")

        except Exception as e:
            st.error(f"⚠️ Error: {str(e)}")
