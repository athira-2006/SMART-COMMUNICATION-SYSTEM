import speech_recognition as sr


def listen_for_speech():
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            print("Adjusting microphone...")
            recognizer.adjust_for_ambient_noise(source, duration=1)

            print("Listening... Please speak.")
            audio = recognizer.listen(
                source,
                timeout=10,
                phrase_time_limit=7
            )

        print("Converting speech to text...")
        text = recognizer.recognize_google(audio)

        print("Recognized:", text)
        return text

    except sr.WaitTimeoutError:
        return "No speech detected. Please try again."

    except sr.UnknownValueError:
        return "Sorry, I could not understand your speech."

    except sr.RequestError:
        return "Recognition service error. Check your internet."

    except OSError:
        return "Microphone error. Check microphone permissions."

    except Exception as error:
        print("Error:", error)
        return "An unexpected error occurred."  