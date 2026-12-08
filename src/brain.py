import ollama
import json
from hippocampus import Hippocampus, Memory
from reflection_schematic import REFLECTION_SCHEMATIC
from response_schematic import RESPONSE_SCHEMATIC


class Brain:
    def __init__(self, model='qwen2.5:3b'):
        # Gerards base model lives on this web
        self.client = ollama.Client(host='http://127.0.0.1:11434')
        self.model = model

        # History is the current conversation
        self.history = []
        self.unprocessed_history = []
        self.history_limit = 20

        # Load in Gerards Hippocampus
        self.hippocampus = Hippocampus()
        self.refresh_memories()
                
        # Get his hard coded personality file
        with open("src/data/personality.txt", "r") as file:
            self.personality = file.read()

        # Reflection prompt
        with open("src/data/reflect_prompt.txt", "r") as file:
            self.reflection_prompt = file.read()

    def refresh_memories(self):
        self.memories = self.hippocampus.get_all_memories()

        self.readable_memories = "\n".join(memory.to_context() for memory in self.memories)
            
    # Calls the base model and feeds all memories/personality file
    def respond(self, text):
        
        # saves the initial message into history
        user_message = {
            "role" : "user",
            "content" : text
        }
        self.history.append(user_message)
        self.unprocessed_history.append(user_message)
        
        # Builds the message for the AI call
        messages = [{"role": "system", "content": self.personality + "\n\nKnown Memories:\n" + self.readable_memories}] + self.history

        print("Gerard is thinking...")
        
        #Gets the response
        response = self.client.chat(
            model=self.model,
            messages=messages,
            format=RESPONSE_SCHEMATIC,
            think=False
        )
        content = json.loads(response.message.content)

        print(
            f"Ollama took {(response.total_duration or 0) / 1e9:.2f}s "
            f"(load {(response.load_duration or 0) / 1e9:.2f}s, "
            f"prompt {(response.prompt_eval_duration or 0) / 1e9:.2f}s, "
            f"generation {(response.eval_duration or 0) / 1e9:.2f}s)"
        )
        
        answer = content["response"]
        should_reflect = content["should_reflect"]
        expect_response = content["expect_response"]

        # Gets the response for history
        gerard_message = {
            "role" : "assistant",
            "content" : answer,
        }

        self.history.append(gerard_message)
        self.unprocessed_history.append(gerard_message)

        # History limits
        self.history = self.history[-self.history_limit:]

        if should_reflect:
            print("Gerard is reflecting..")
            self.helper_reflect()
        
        
        return answer, expect_response


    def helper_reflect(self):
        if not self.unprocessed_history:
            return

        content = self.reflect()

        print(json.dumps(content, indent=4))

        self.process_reflection(content)
        self.refresh_memories()
        self.unprocessed_history.clear()

        
    def reflect(self):

        print("UNPROCESSED HISTORY:")
        print(json.dumps(self.unprocessed_history, indent=4))

        # Make it readable
        memory_context = "\n".join(f"ID: {memory.id} {memory.to_context()}" for memory in self.memories)

        pending_count = len(self.unprocessed_history)
        
        # Prompt the model with history, prompt, and curr memories.
        response = self.client.chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": self.reflection_prompt  
                },
                {
                    "role": "user",
                    "content": json.dumps({
                        "existing_memories": memory_context,
                        "recent_context": self.history[:pending_count if pending_count  else self.history],
                        "conversation": self.unprocessed_history
                    })
                }
            ],
            format=REFLECTION_SCHEMATIC,
            think=False
        )

        return json.loads(response.message.content)

    #Process Gerards reflecting
    def process_reflection(self, content: dict):
        # Get the actions
        for action in content["actions"]:

            #Make sure he is a good boy
            if action["action"] not in ("add", "update"):
                raise ValueError("Invalid reflection action")
            
            if type(action["importance"]) is not int or not 1 <= action["importance"] <= 10:
                raise ValueError("Invalid importance update")

            #Create a new memory to use for editing / adding
            memory = Memory(
                category=action["category"],
                content=action["content"],
                importance=action["importance"]
            )

            #For adding
            if action["action"] == "add":
                self.hippocampus.add_memory(memory)

            #For updating
            elif action["action"] == "update":
                memory.id = action.get("id")

                if type(memory.id) is not int:
                    raise ValueError("Memory does not exist")
                
                if not self.hippocampus.update_memory(memory):
                    raise ValueError(f"Memory {memory.id} does not exist")

    def close(self):
        print("Gerard is saving his memories...")

        try:
            self.helper_reflect()
        finally:
            self.hippocampus.close()



if __name__ == "__main__":
    brain = Brain()

    print(brain.respond("Actually, my favorite programming language is C++ now."))

    brain.helper_reflect()

    print(brain.readable_memories)
        
                
    
