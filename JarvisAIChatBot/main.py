import speech_recognition as sr
import pyttsx3
import webbrowser
import requests
import pywhatkit

# Initialize text-to-speech engine
engine = pyttsx3.init()
engine.setProperty("rate", 200)  # Speed of speech
engine.setProperty("volume", 1.0)  # Volume (0.0 to 1.0)

# Set voice (optional - change index for male/female voice)
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)

# API Keys
news_api_key = "b52691026a054be0b8d0a25322a59a91"
gemini_api_key = "AIzaSyCUYOGYUIzZAcmXOzo4tgyxY81kqv2IlPk"

# Speak function
def speech(text):
    print("Jarvis says:", text)
    engine.say(text)
    engine.runAndWait()

# News function
def get_news():
    url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={news_api_key}"
    try:
        response = requests.get(url)
        data = response.json()
        if "articles" in data:
            articles = data["articles"][:5]
            speech("Here are the top news headlines.")
            for index, article in enumerate(articles, 1):
                title = article.get("title", "No title")
                print(f"{index}. {title}")
                speech(title)
        else:
            speech("Sorry, I couldn't fetch the news.")
    except Exception as e:
        print("Error:", e)
        speech("Error fetching news.")

# Gemini AI function
def ai(user_command):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_api_key}"
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": user_command
                    }
                ]
            }
        ]
    }
    try:
        response = requests.post(url, headers={"Content-Type": "application/json"}, json=payload)
        if response.status_code == 200:
            data = response.json()
            reply = data['candidates'][0]['content']['parts'][0]['text'].replace("*", "")
            return reply
        else:
            return "Error talking to Gemini."
    except Exception as e:
        print("Gemini error:", e)
        return "Something went wrong."

# Command execution
def execute_command(user_command):
    user_command = user_command.lower()

    if "open google" in user_command:
        speech("Opening Google")
        webbrowser.open("https://www.google.com")

    elif "open youtube" in user_command:
        speech("Opening YouTube")
        webbrowser.open("https://www.youtube.com")

    elif "open my youtube channel" in user_command:
        speech("Opening Shah's Entertainment")
        webbrowser.open("https://www.youtube.com/@shahsentertainment4278")

    elif "open spotify" in user_command:
        speech("Opening Spotify and your playlist")
        webbrowser.open("https://open.spotify.com/collection/tracks")

    elif "tell me the news" in user_command or "latest news" in user_command:
        get_news()

    elif "play" in user_command:
        songname = user_command.replace("play", "").strip()
        if songname:
            speech(f"Playing {songname} on YouTube")
            pywhatkit.playonyt(songname)
        else:
            speech("Please tell me the name of the song to play.")

    else:
        reply = ai(user_command)
        speech(reply)

# Main voice assistant loop
speech("Initializing Jarvis!")
recognizer = sr.Recognizer()

while True:
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            print("Waiting for your command. Say 'Jarvis' to begin!")
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
            trigger = recognizer.recognize_google(audio).lower()
            print("You said:", trigger)

            if "jarvis" in trigger:
                speech("Yes, how can I help you?")
                with sr.Microphone() as source2:
                    recognizer.adjust_for_ambient_noise(source2, duration=0.5)
                    audio2 = recognizer.listen(source2, timeout=5, phrase_time_limit=7)
                    try:
                        user_command = recognizer.recognize_google(audio2)
                        print("Command received:", user_command)
                        speech(f"You said: {user_command}")
                        execute_command(user_command)
                    except sr.UnknownValueError:
                        speech("Sorry, I didn't get the command.")
                    except sr.RequestError as e:
                        speech("There was a problem with the recognition system.")
            else:
                print("Wake word not detected.")

    except sr.WaitTimeoutError:
        print("No speech detected within the timeout period.")
    except sr.UnknownValueError:
        print("Could not understand.")
    except sr.RequestError as e:
        print(f"Google error: {e}")
