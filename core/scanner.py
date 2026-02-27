import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
import cv2
import pytesseract
import re

# Optional face recognition
try:
    import face_recognition
    FACE_AVAILABLE = True
except ImportError:
    FACE_AVAILABLE = False

# Optional audio recognition
try:
    import speech_recognition as sr
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False


class PrivacyScanner:

    # =====================================
    # IMAGE SCANNING
    # =====================================
    def scan_image(self, img_np):

        pii_results = []

        gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
        gray = cv2.GaussianBlur(gray, (5, 5), 0)

        data = pytesseract.image_to_data(
            gray,
            output_type=pytesseract.Output.DICT
        )

        cc_pattern = re.compile(r"\b(?:\d[ -]*?){13,16}\b")

        for i in range(len(data["text"])):

            text = data["text"][i].strip()

            if cc_pattern.search(text):

                x = data["left"][i]
                y = data["top"][i]
                w = data["width"][i]
                h = data["height"][i]

                pii_results.append({
                    "type": "CREDIT_CARD",
                    "text": text,
                    "box": (x, y, w, h)
                })

        # -------- FACE DETECTION (if installed) --------
        faces = []

        if FACE_AVAILABLE:
            rgb = img_np
            face_locations = face_recognition.face_locations(rgb)

            for (top, right, bottom, left) in face_locations:
                x = left
                y = top
                w = right - left
                h = bottom - top
                faces.append((x, y, w, h))

        return pii_results, faces

    # =====================================
    # TEXT SCANNING
    # =====================================
    def scan_text(self, text):
        pattern = re.compile(r"\b(?:\d[ -]*?){13,16}\b")
        return list(pattern.finditer(text))

    # =====================================
    # AUDIO SCANNING (if installed)
    # =====================================
    def scan_audio(self, file_path):

        if not AUDIO_AVAILABLE:
            return []

        recognizer = sr.Recognizer()

        with sr.AudioFile(file_path) as source:
            audio = recognizer.record(source)

        try:
            text = recognizer.recognize_google(audio)
            return self.scan_text(text)
        except:
            return []