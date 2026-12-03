from kokoro import KPipeline
import sounddevice as sd

class Mouth:
    def __init__(self, voice="bm_george", speed=1.0):
        self.pipeline = KPipeline(lang_code="b")
        self.voice = voice
        self.speed = speed
        
    def speak(self, text="I am testing my voice."):
        print("Gerard is speaking...")
        mouth = self.pipeline(
            text,
            voice=self.voice,
            speed=self.speed
        )

        for _, _, audio in mouth:
            sd.play(audio.numpy(), samplerate=24000)
            sd.wait()
    
if __name__ == "__main__":
    mouth = Mouth()
    mouth.speak("My name is Gereard. Coleson, Coleson, coleson")
