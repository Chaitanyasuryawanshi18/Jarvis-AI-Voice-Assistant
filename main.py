
import speech_recognition as sr
import webbrowser
import requests
import pygame
import os
import tempfile
import time

from gtts import gTTS
import musicLibrary


# ---------------- INITIALIZATION ----------------

recognizer = sr.Recognizer()

NEWS_API_KEY = "YOUR_NEWS_API_KEY"  # Replace with your actual News API key

pygame.mixer.init()


# ---------------- TEXT TO SPEECH ----------------

def speak(text):

    print("Jarvis:", text)

    temp_file = None

    try:
        tts = gTTS(text=text, lang='en')

        # Create a unique temporary MP3 file
        temp = tempfile.NamedTemporaryFile(
            suffix=".mp3",
            delete=False
        )

        temp_file = temp.name
        temp.close()

        tts.save(temp_file)

        # Stop previous audio if any
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()

        # Load and play audio
        pygame.mixer.music.load(temp_file)
        pygame.mixer.music.play()

        # Wait until speech finishes
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        # Release audio file
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()

    except Exception as e:
        print("Speech Error:", e)

    finally:

        # Delete temporary MP3 safely
        if temp_file and os.path.exists(temp_file):

            for attempt in range(5):

                try:
                    os.remove(temp_file)
                    break

                except PermissionError:
                    time.sleep(0.3)

                except Exception as e:
                    print("File cleanup error:", e)
                    break


# ---------------- NEWS FUNCTION ----------------

def fetch_news():

    try:

        url = (
            "https://newsapi.org/v2/top-headlines"
            f"?country=us&apiKey={NEWS_API_KEY}"
        )

        response = requests.get(url, timeout=10)

        data = response.json()

        if data.get("status") != "ok":
            speak("Sorry, I could not fetch the news.")
            print(data)
            return

        articles = data.get("articles", [])

        if not articles:
            speak("No news headlines are available.")
            return

        speak("Here are today's top news headlines.")

        for article in articles[:5]:

            headline = article.get("title")

            if headline:
                print(headline)
                speak(headline)

    except requests.RequestException as e:

        print("News Error:", e)
        speak("Unable to connect to the news service.")


# ---------------- COMMAND PROCESSING ----------------

def processCommand(command):

    command = command.lower()

    print("Command:", command)

    # Open Google
    if "open google" in command:

        speak("Opening Google")
        webbrowser.open("https://google.com")

    # Open YouTube
    elif "open youtube" in command:

        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")

    # Open Facebook
    elif "open facebook" in command:

        speak("Opening Facebook")
        webbrowser.open("https://facebook.com")

    # Open Instagram
    elif "open instagram" in command:

        speak("Opening Instagram")
        webbrowser.open("https://instagram.com")

    # Open GitHub
    elif "open github" in command:

        speak("Opening GitHub")
        webbrowser.open("https://github.com")

    # Fetch news
    elif "news" in command:

        fetch_news()

    # Play music
    elif command.startswith("play"):

        song = command.replace("play", "", 1).strip()

        if song in musicLibrary.music:

            link = musicLibrary.music[song]

            speak("Playing " + song)

            webbrowser.open(link)

        else:

            speak("Sorry, I could not find that song.")

    # Exit Jarvis
    elif "exit" in command or "stop" in command:

        speak("Goodbye! Have a nice day.")

        return False

    else:

        speak("Sorry, I don't understand that command.")

    return True


# ---------------- MAIN PROGRAM ----------------

if __name__ == "__main__":

    speak("Initializing Jarvis")

    running = True

    while running:

        try:

            with sr.Microphone() as source:

                print("\nListening for wake word...")

                recognizer.adjust_for_ambient_noise(
                    source,
                    duration=0.5
                )

                audio = recognizer.listen(
                    source,
                    timeout=None,
                    phrase_time_limit=3
                )

            try:

                word = recognizer.recognize_google(audio)

                print("You said:", word)

                # Wake word detection
                if "jarvis" in word.lower():

                    speak("Yeah, I am listening.")

                    with sr.Microphone() as source:

                        print("Jarvis activated. Listening for command...")

                        recognizer.adjust_for_ambient_noise(
                            source,
                            duration=0.5
                        )

                        audio = recognizer.listen(
                            source,
                            timeout=5,
                            phrase_time_limit=7
                        )

                    command = recognizer.recognize_google(audio)

                    running = processCommand(command)

            except sr.UnknownValueError:

                print("Could not understand audio.")

            except sr.RequestError as e:

                print("Speech Recognition Error:", e)

                time.sleep(2)

            except sr.WaitTimeoutError:

                print("Listening timeout.")

        except KeyboardInterrupt:

            print("\nJarvis stopped.")
            break

        except Exception as e:

            print("Main Error:", e)
            time.sleep(1)


    # ---------------- SHUTDOWN ----------------

    pygame.mixer.quit()

    print("Jarvis has been stopped.")
