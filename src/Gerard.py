from brain import Brain
from ears import VoiceRecorder
from mouth import Mouth


def main():
    mouth = Mouth()
    ears = VoiceRecorder()
    brain = Brain()
    expect_response = False
    
    try:
        while True:
            text = ears.listen(require_wake_word=not expect_response)

            if not text:
                expect_response = False
                continue
            
            response, expect_response = brain.respond(text)
            
            print(f'You: {text}')
            print(f'Gerard: {response}')
            
            mouth.speak(response)
            
    except KeyboardInterrupt:
        print('\nGoodbye!')
        brain.close()


if __name__ == '__main__':
    main()
