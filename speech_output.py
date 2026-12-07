import subprocess
import base64


class SpeechOutput:
    def speak(self, message):
        try:
            print("Speaking:", message)

            # Convert the message safely for PowerShell
            encoded_message = base64.b64encode(
                message.encode("utf-8")
            ).decode("ascii")

            command = (
                "Add-Type -AssemblyName System.Speech; "
                "$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                f"$message = [Text.Encoding]::UTF8.GetString("
                f"[Convert]::FromBase64String('{encoded_message}')); "
                "$speaker.Speak($message); "
                "$speaker.Dispose()"
            )

            subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-Command",
                    command
                ],
                check=True
            )

        except Exception as error:
            print("Speech error:", error)


if __name__ == "__main__":
    speaker = SpeechOutput()

    messages = [
        "I am hungry",
        "I need water",
        "I need to use the bathroom",
        "I need help",
        "Thank you"
    ]

    for message in messages:
        speaker.speak(message)

    print("Speech test completed.")