import speech_recognition as sr


def convert_voice_to_text():
    recognizer = sr.Recognizer()

    print("\n================================")
    print("   VOICE-TO-TEXT SYSTEM")
    print("================================")
    print("Preparing microphone...")

    try:
        with sr.Microphone() as source:
            print("Adjusting microphone...")
            recognizer.adjust_for_ambient_noise(source, duration=1)

            print("\nSpeak now! Say something like:")
            print("'I need water'")
            print("\nListening...")

            audio = recognizer.listen(
                source,
                timeout=10,
                phrase_time_limit=5
            )

        print("\nProcessing your speech...")

        text = recognizer.recognize_google(audio)

        print("\n--------------------------------")
        print("RECOGNIZED TEXT:")
        print(text)
        print("--------------------------------")

        return text

    except sr.WaitTimeoutError:
        print("\nNo speech detected.")
        print("Please run the program again and speak.")

    except sr.UnknownValueError:
        print("\nSorry, I could not understand your speech.")
        print("Please speak clearly and try again.")

    except sr.RequestError as error:
        print("\nSpeech recognition service error.")
        print("Check your internet connection.")
        print("Details:", error)

    except OSError as error:
        print("\nMicrophone error!")
        print("Check your microphone connection and permissions.")
        print("Details:", error)

    except Exception as error:
        print("\nAn unexpected error occurred:")
        print(type(error).__name__, ":", error)

    return ""


if __name__ == "__main__":
    print("Starting program...")
    result = convert_voice_to_text()

    if result:
        print("\nSUCCESS! Voice converted to text.")
    else:
        print("\nNo text was received.")

    input("\nPress Enter to close...")