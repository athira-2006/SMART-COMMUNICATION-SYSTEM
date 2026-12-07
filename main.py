import customtkinter as ctk
import cv2
import mediapipe as mp
import threading
import time
from PIL import Image

from gesture_classifier import GestureClassifier
from speech_output import SpeechOutput
from voice_input import listen_for_speech


# ---------------- GUI SETTINGS ----------------

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


# ---------------- MAIN APPLICATION ----------------

class SmartCommunicationApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Smart Communication System")
        self.geometry("1120x780")
        self.minsize(900, 680)

        self.classifier = GestureClassifier()
        self.speaker = SpeechOutput()

        self.camera = None
        self.hands = None
        self.camera_running = False
        self.camera_thread = None

        self.last_message = ""
        self.candidate_message = ""
        self.candidate_start = time.time()
        self.last_spoken_time = 0

        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils

        self.create_interface()

        self.protocol("WM_DELETE_WINDOW", self.close_app)

    # ---------------- CREATE GUI ----------------

    def create_interface(self):

        # Main window layout
        self.configure(fg_color="#F3F6FB")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # ---------------- HEADER ----------------
        header = ctk.CTkFrame(
            self, fg_color="#14213D", corner_radius=18
        )
        header.grid(row=0, column=0, padx=22, pady=(18, 12), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="SMART COMMUNICATION SYSTEM",
            font=("Arial", 25, "bold"),
            text_color="#FFFFFF"
        ).pack(pady=(17, 4))

        ctk.CTkLabel(
            header,
            text="AI & ML BASED GESTURE RECOGNITION  •  VOICE ASSISTANCE",
            font=("Arial", 12, "bold"),
            text_color="#B8D7F5"
        ).pack(pady=(0, 16))

        # ---------------- MAIN CONTENT ----------------
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.grid(row=1, column=0, padx=22, pady=4, sticky="nsew")
        main_frame.grid_columnconfigure(0, weight=3, uniform="panels")
        main_frame.grid_columnconfigure(1, weight=2, uniform="panels")
        main_frame.grid_rowconfigure(0, weight=1)

        # ---------------- CAMERA CARD ----------------
        camera_panel = ctk.CTkFrame(
            main_frame, fg_color="#FFFFFF",
            corner_radius=18, border_width=1, border_color="#DCE5F0"
        )
        camera_panel.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="nsew")
        camera_panel.grid_columnconfigure(0, weight=1)
        camera_panel.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            camera_panel,
            text="LIVE GESTURE DETECTION",
            font=("Arial", 18, "bold"),
            text_color="#14213D"
        ).grid(row=0, column=0, pady=(18, 10))

        self.camera_label = ctk.CTkLabel(
            camera_panel,
            text="CAMERA IS STOPPED\n\nSelect START CAMERA to begin",
            font=("Arial", 16, "bold"),
            text_color="#64748B",
            fg_color="#EAF0F8",
            corner_radius=14
        )
        self.camera_label.grid(
            row=1, column=0, padx=16, pady=8, sticky="nsew"
        )

        camera_controls = ctk.CTkFrame(camera_panel, fg_color="transparent")
        camera_controls.grid(row=2, column=0, padx=16, pady=(8, 18), sticky="ew")
        camera_controls.grid_columnconfigure((0, 1), weight=1)

        self.start_button = ctk.CTkButton(
            camera_controls,
            text="▶  START CAMERA",
            height=44,
            corner_radius=10,
            fg_color="#087F8C",
            hover_color="#066A75",
            font=("Arial", 13, "bold"),
            command=self.start_camera
        )
        self.start_button.grid(row=0, column=0, padx=(0, 6), sticky="ew")

        self.stop_button = ctk.CTkButton(
            camera_controls,
            text="■  STOP CAMERA",
            height=44,
            corner_radius=10,
            fg_color="#D64550",
            hover_color="#B8323C",
            font=("Arial", 13, "bold"),
            command=self.stop_camera,
            state="disabled"
        )
        self.stop_button.grid(row=0, column=1, padx=(6, 0), sticky="ew")

        # ---------------- COMMUNICATION CARD ----------------
        communication_panel = ctk.CTkFrame(
            main_frame, fg_color="#FFFFFF",
            corner_radius=18, border_width=1, border_color="#DCE5F0"
        )
        communication_panel.grid(row=0, column=1, padx=(10, 0), pady=5, sticky="nsew")
        communication_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            communication_panel,
            text="COMMUNICATION",
            font=("Arial", 18, "bold"),
            text_color="#14213D"
        ).grid(row=0, column=0, pady=(18, 12))

        ctk.CTkLabel(
            communication_panel,
            text="DETECTED MESSAGE",
            font=("Arial", 11, "bold"),
            text_color="#64748B"
        ).grid(row=1, column=0, pady=(0, 5))

        self.message_label = ctk.CTkLabel(
            communication_panel,
            text="Waiting for gesture...",
            font=("Arial", 19, "bold"),
            text_color="#14213D",
            fg_color="#E8F7F7",
            corner_radius=12,
            wraplength=300,
            height=82
        )
        self.message_label.grid(
            row=2, column=0, padx=15, pady=(0, 8), sticky="ew"
        )

        self.status_label = ctk.CTkLabel(
            communication_panel,
            text="●  READY",
            font=("Arial", 12, "bold"),
            text_color="#087F8C"
        )
        self.status_label.grid(row=3, column=0, pady=(0, 10))

        # Quick communication buttons
        ctk.CTkLabel(
            communication_panel,
            text="QUICK MESSAGES",
            font=("Arial", 12, "bold"),
            text_color="#334155"
        ).grid(row=4, column=0, pady=(2, 6))

        quick_frame = ctk.CTkFrame(communication_panel, fg_color="transparent")
        quick_frame.grid(row=5, column=0, padx=15, sticky="ew")
        quick_frame.grid_columnconfigure((0, 1), weight=1)

        quick_messages = [
            ("I NEED WATER", "I need water"),
            ("I NEED HELP", "I need help"),
            ("I AM HUNGRY", "I am hungry"),
            ("THANK YOU", "Thank you"),
        ]

        for index, (label, message) in enumerate(quick_messages):
            button = ctk.CTkButton(
                quick_frame,
                text=label,
                height=34,
                corner_radius=8,
                fg_color="#E5EEF8",
                hover_color="#CFDFF0",
                text_color="#17324D",
                font=("Arial", 11, "bold"),
                command=lambda text=message: self.speak_quick_message(text)
            )
            button.grid(
                row=index // 2, column=index % 2,
                padx=4, pady=4, sticky="ew"
            )

        ctk.CTkLabel(
            communication_panel,
            text="TYPE A MESSAGE",
            font=("Arial", 12, "bold"),
            text_color="#334155"
        ).grid(row=6, column=0, pady=(12, 5))

        self.text_entry = ctk.CTkEntry(
            communication_panel,
            placeholder_text="Type a message here...",
            height=40,
            corner_radius=9,
            border_color="#B9C9DC"
        )
        self.text_entry.grid(row=7, column=0, padx=15, pady=(0, 7), sticky="ew")

        self.speak_button = ctk.CTkButton(
            communication_panel,
            text="🔊  SPEAK MESSAGE",
            height=40,
            corner_radius=9,
            fg_color="#2563A6",
            hover_color="#1D4F86",
            font=("Arial", 12, "bold"),
            command=self.speak_typed_message
        )
        self.speak_button.grid(row=8, column=0, padx=15, pady=4, sticky="ew")

        self.voice_button = ctk.CTkButton(
            communication_panel,
            text="🎙  SPEAK AND CONVERT TO TEXT",
            height=40,
            corner_radius=9,
            fg_color="#087F8C",
            hover_color="#066A75",
            font=("Arial", 11, "bold"),
            command=self.start_voice_input
        )
        self.voice_button.grid(row=9, column=0, padx=15, pady=(4, 16), sticky="ew")

        # ---------------- FOOTER ----------------
        ctk.CTkLabel(
            self,
            text="Accessible communication • Gesture to text • Text to speech • Voice to text",
            font=("Arial", 11),
            text_color="#64748B"
        ).grid(row=2, column=0, pady=(7, 12))

    def speak_quick_message(self, message):
        self.message_label.configure(text=message)
        self.status_label.configure(text="●  SPEAKING QUICK MESSAGE", text_color="#2563A6")
        threading.Thread(
            target=self.speaker.speak,
            args=(message,),
            daemon=True
        ).start()

    # ---------------- START CAMERA ----------------

    def start_camera(self):

        if self.camera_running:
            return

        camera = cv2.VideoCapture(0)

        if not camera.isOpened():
            camera.release()
            self.status_label.configure(
                text="●  CAMERA ERROR"
            )
            return

        self.camera = camera

        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )

        self.camera_running = True
        self.candidate_message = ""
        self.last_message = ""
        self.last_spoken_time = 0

        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")

        self.status_label.configure(
            text="●  CAMERA RUNNING"
        )

        self.camera_thread = threading.Thread(
            target=self.camera_loop,
            daemon=True
        )
        self.camera_thread.start()

    # ---------------- PROCESS CAMERA ----------------

    def camera_loop(self):

        while self.camera_running:

            if self.camera is None:
                break

            success, frame = self.camera.read()

            if not success:
                break

            frame = cv2.flip(frame, 1)

            rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            results = self.hands.process(rgb)

            landmarks = None

            if results.multi_hand_landmarks:

                hand = results.multi_hand_landmarks[0]
                landmarks = hand.landmark

                self.mp_draw.draw_landmarks(
                    frame,
                    hand,
                    self.mp_hands.HAND_CONNECTIONS
                )

            message = self.classifier.classify(landmarks)

            cv2.putText(
                frame,
                message,
                (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            now = time.time()

            if message in [
                "Show your hand",
                "Gesture not recognized"
            ]:
                self.candidate_message = ""
                self.last_message = ""

            else:

                if message != self.candidate_message:
                    self.candidate_message = message
                    self.candidate_start = now

                elif now - self.candidate_start >= 1.0:

                    if (
                        message != self.last_message
                        or now - self.last_spoken_time >= 4.0
                    ):

                        self.last_message = message
                        self.last_spoken_time = now

                        threading.Thread(
                            target=self.speaker.speak,
                            args=(message,),
                            daemon=True
                        ).start()

            # Convert frame for display
            frame_rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            self.after(
                0,
                self.update_display,
                frame_rgb,
                message
            )

        self.after(0, self.camera_finished)

    # ---------------- UPDATE GUI ----------------

    def update_display(self, frame, message):

        if not self.camera_running:
            return

        image = Image.fromarray(frame)
        image.thumbnail((550, 350))

        photo = ctk.CTkImage(
            light_image=image,
            dark_image=image,
            size=image.size
        )

        self.camera_label.configure(
            image=photo,
            text=""
        )

        self.camera_label.image = photo

        if message not in [
            "Show your hand",
            "Gesture not recognized"
        ]:
            self.message_label.configure(text=message)
            self.status_label.configure(
                text="●  GESTURE DETECTED"
            )

        elif message == "Gesture not recognized":
            self.message_label.configure(
                text="Gesture not recognized"
            )
            self.status_label.configure(
                text="●  TRY ANOTHER GESTURE"
            )

        else:
            self.message_label.configure(
                text="Show your hand"
            )
            self.status_label.configure(
                text="●  SEARCHING FOR HAND"
            )

    # ---------------- STOP CAMERA ----------------

    def stop_camera(self):

        self.camera_running = False

        if self.camera is not None:
            self.camera.release()
            self.camera = None

        if self.hands is not None:
            self.hands.close()
            self.hands = None

        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")

        self.camera_label.configure(
            image=None,
            text="Camera stopped.\nClick START CAMERA to restart."
        )

        self.message_label.configure(
            text="Waiting for gesture..."
        )

        self.status_label.configure(
            text="●  CAMERA STOPPED"
        )

    def camera_finished(self):

        if self.camera_running:
            self.camera_running = False

            if self.camera is not None:
                self.camera.release()
                self.camera = None

            if self.hands is not None:
                self.hands.close()
                self.hands = None

            self.start_button.configure(state="normal")
            self.stop_button.configure(state="disabled")

            self.status_label.configure(
                text="●  CAMERA STOPPED"
            )

    # ---------------- SPEAK TYPED MESSAGE ----------------

    def speak_typed_message(self):

        message = self.text_entry.get().strip()

        if not message:
            self.status_label.configure(
                text="●  TYPE A MESSAGE FIRST"
            )
            return

        self.message_label.configure(text=message)
        self.status_label.configure(
            text="●  SPEAKING MESSAGE"
        )

        threading.Thread(
            target=self.speaker.speak,
            args=(message,),
            daemon=True
        ).start()

    # ---------------- VOICE TO TEXT ----------------

     # ---------------- VOICE TO TEXT ----------------

    def start_voice_input(self):
        self.voice_button.configure(state="disabled")
        self.message_label.configure(text="Listening... Please speak.")
        self.status_label.configure(text="●  LISTENING...")

        print("Voice input started.")

        self.voice_thread = threading.Thread(
            target=self.voice_input_worker,
            daemon=True
        )
        self.voice_thread.start()

    def voice_input_worker(self):
        try:
            message = listen_for_speech()

            print("Text returned to GUI:", message)

            self.after(
                0,
                lambda: self.finish_voice_input(message)
            )

        except Exception as error:
            print("Voice input error:", error)

            self.after(
                0,
                lambda: self.finish_voice_input(
                    "Error receiving voice input."
                )
            )

    def finish_voice_input(self, message):
        self.voice_button.configure(state="normal")

        # Display recognized words in the GUI
        self.message_label.configure(text=message)

        if message:
            self.status_label.configure(
                text="●  VOICE INPUT COMPLETED"
            )
        else:
            self.status_label.configure(
                text="●  NO TEXT RECEIVED"
            )

    # ---------------- CLOSE APPLICATION ----------------

    def close_app(self):

        self.camera_running = False

        if self.camera is not None:
            self.camera.release()
            self.camera = None

        if self.hands is not None:
            self.hands.close()
            self.hands = None

        self.destroy()


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":

    print("Starting Smart Communication System...")

    try:
        app = SmartCommunicationApp()
        print("GUI created successfully.")
        app.mainloop()

    except Exception as error:
        import traceback
        traceback.print_exc()
        input("An error occurred. Press Enter to close.")