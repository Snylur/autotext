import json
import re
import time
import pyautogui
import pyperclip
import sounddevice as sd
from vosk import Model, KaldiRecognizer

time.sleep(1)

pyautogui.hotkey("shift", "a")  # macOS paste
pyautogui.press("backspace")

# 🔹 Clean text: only alphabetical, lowercase, spaces
def clean_text(text):
    return '**AUTO:** ' + re.sub(r'[^a-zA-Z\s]', '', text).lower().strip()

def main():
    # Load Vosk model
    model = Model("vosk-model-en-us-0.22")  # <-- replace with your model path
    recognizer = KaldiRecognizer(model, 16000)

    buffer = []
    last_speech_time = time.time()
    pause_limit = 1.5  # seconds of silence = end of message

    print("🎤 Listening... (pause 3s = send message)")

    # Open mic stream once
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                           channels=1) as stream:
        while True:
            data, _ = stream.read(4000)

            # 🔹 Convert to raw bytes for Vosk
            data_bytes = bytes(data)

            if recognizer.AcceptWaveform(data_bytes):
                result = recognizer.Result()
                text = json.loads(result).get("text", "")
                if text:
                    print("Heard:", text)
                    buffer.append(text)
                    last_speech_time = time.time()
            else:
                # if silence longer than pause_limit, flush buffer
                if time.time() - last_speech_time > pause_limit and buffer:
                    message = " ".join(buffer)
                    message = clean_text(message)
                    words = message.split()

                    if len(words) > 3:
                        print(f"📨 Sending: {message}")
                        pyperclip.copy(message)
                        pyautogui.hotkey("command", "v")  # macOS paste
                        pyautogui.press("enter")
                    else:
                        print("⚠️ Ignored short message.")

                    buffer = []  # reset
                    last_speech_time = time.time()

if __name__ == "__main__":
    main()
