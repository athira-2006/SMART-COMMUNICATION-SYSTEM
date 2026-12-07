class GestureClassifier:

    def classify(self, landmarks):

        if landmarks is None:
            return "Show your hand"

        # Detect whether each finger is raised
        thumb = landmarks[4].x < landmarks[3].x
        index = landmarks[8].y < landmarks[6].y
        middle = landmarks[12].y < landmarks[10].y
        ring = landmarks[16].y < landmarks[14].y
        pinky = landmarks[20].y < landmarks[18].y

        fingers = [thumb, index, middle, ring, pinky]

        # Existing gestures
        if fingers == [False, False, False, False, False]:
            return "I am hungry"

        elif fingers == [False, True, False, False, False]:
            return "I need water"

        elif fingers == [False, True, True, False, False]:
            return "I need to use the bathroom"

        elif fingers == [False, True, True, True, True]:
            return "I need help"

        elif fingers == [True, True, True, True, True]:
            return "Thank you"

        # Additional custom gestures
        elif fingers == [True, False, False, False, False]:
            return "I need food"

        elif fingers == [True, True, False, False, False]:
            return "Call someone"

        elif fingers == [True, True, True, False, False]:
            return "Yes"

        elif fingers == [False, False, False, False, True]:
            return "No"

        elif fingers == [False, True, True, True, False]:
            return "I am feeling sick"

        elif fingers == [False, True, False, False, True]:
            return "Please wait"

        elif fingers == [True, False, False, False, True]:
            return "I want to go outside"

        elif fingers == [True, True, False, False, True]:
            return "I need assistance"

        elif fingers == [False, True, False, True, False]:
            return "Please come here"

        elif fingers == [True, False, True, False, False]:
            return "I am okay"

        else:
            return "Gesture not recognized"