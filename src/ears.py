import numpy as np
import sounddevice as sd
import openwakeword
import whisper
from openwakeword.model import Model
from collections import deque


class VoiceRecorder:
    def __init__(self, whisper_model='base'):
        self.sample_rate = 16000
        self.chunk_size = 1280
        self.threshold = 0.5

        openwakeword.utils.download_models()

        self.model = Model(
            wakeword_models=["hey_jarvis"],
            inference_framework="onnx"
        )
        self.whisper = whisper.load_model(whisper_model, device='cpu')

        self.buffer = deque(maxlen=25)
        self.state = "hibernating"

    def detect_wake_word(self, audio):
        predictions = self.model.predict(audio)

        return predictions.get("hey_jarvis", 0) > self.threshold

    def is_silent(self, audio):
        normalized = audio.astype(np.float32) / 32768.0
        volume = np.sqrt(np.mean(normalized ** 2))

        return volume < 0.015

    def listen(self, *, require_wake_word=True):
        audio = self.record(require_wake_word=require_wake_word)
        if audio.size == 0:
            return ""
        return self.whisper.transcribe(audio, fp16=False)['text'].strip()

    def record(self, *, require_wake_word=True):
        self.state = "hibernating" if require_wake_word else "listening"

        self.buffer.clear()
        self.model.reset()

        frames = []
        silent_chunks = 0
        waiting_chunks = 0
        speech_detected = False

        print(f"Gerard is {self.state}...")

        with sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="int16",
            blocksize=self.chunk_size
        ) as stream:

            while True:
                audio, _ = stream.read(self.chunk_size)
                audio = audio.flatten()

                if self.state == "hibernating":
                    self.buffer.append(audio.copy())

                    if self.detect_wake_word(audio):
                        self.state = "listening"
                        frames = list(self.buffer)

                        print("Gerard is listening...")

                elif self.state == "listening":
                    frames.append(audio.copy())

                    if self.is_silent(audio):
                        if speech_detected:
                            silent_chunks += 1
                        else:
                            waiting_chunks += 1
                    else:
                        speech_detected = True
                        silent_chunks = 0

                    # No speech for 8 seconds
                    if not speech_detected and waiting_chunks >= 100:
                        self.state = "hibernating"
                        return np.array([], dtype=np.float32)

                    # Silence after speaking
                    if silent_chunks >= 20:
                        break

                    # Maximum recording length
                    if len(frames) >= 375:
                        break

        self.state = "thinking"

        return np.concatenate(frames).astype(np.float32) / 32768.0
