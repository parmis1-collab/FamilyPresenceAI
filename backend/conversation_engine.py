
from pathlib import Path
from backend.persona_engine import PersonaEngine


BASE_DIR = Path(__file__).resolve().parent


class ConversationEngine:

    def __init__(self, profile_path, ai_provider):
        self.persona_engine = PersonaEngine(profile_path)
        self.ai_provider = ai_provider

    def respond(self, user_message):
        """Generate a consent-aware conversation response."""

        if not isinstance(user_message, str):
            raise ValueError("Message must be a string.")

        if not user_message.strip():
            raise ValueError("Message cannot be empty.")

        system_prompt = (
            self.persona_engine.build_personalized_prompt()
        )

        response = self.ai_provider(
            system_prompt,
            user_message.strip()
        )

        return response


def mock_ai_provider(system_prompt, user_message):
    """Simulated AI response for local testing."""

    return (
        "سلام، از صحبت کردن با شما خوشحالم. "
        "دوست دارید امروز درباره باغبانی صحبت کنیم؟"
    )


if __name__ == "__main__":

    engine = ConversationEngine(
        BASE_DIR / "resident_profile_test.json",
        mock_ai_provider
    )

    print("Sunny Conversation Engine started.")
    print("Local simulation mode.")
    print("Type exit to end the conversation.\n")

    while True:

        message = input("You: ")

        if message.strip().lower() == "exit":
            print("Sunny: خداحافظ، روز خوبی داشته باشید.")
            break

        try:
            response = engine.respond(message)
            print(f"Sunny: {response}\n")

        except (ValueError, PermissionError) as error:
            print(f"Error: {error}")
