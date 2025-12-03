from src.models.deepseek_speciale import DeepSeekSpecialeProvider
import os
from dotenv import load_dotenv

load_dotenv()
provider = DeepSeekSpecialeProvider(
    api_key=os.getenv('DEEPSEEK_API_KEY'),
    timeout=300
)

question = """Alice, Bob, and Charlie run a 100-meter race. They each run at a constant speed throughout the race. When Alice crosses the finish line, Bob is exactly 10 meters behind her. When Bob crosses the finish line, Charlie is exactly 10 meters behind him.

Now Alice and Charlie decide to race each other. Alice will give Charlie a head start: Charlie will start some distance ahead of the usual starting line (so he has less than 100 m to run), while Alice starts from the usual line and runs the full 100 m. Both runners keep exactly the same constant speeds they had in the first race.

Question: How many meters of head start should Alice give Charlie so that they both reach the finish line at exactly the same time?

The claimed answer is 19 meters. Please provide a complete mathematical proof showing whether this answer is correct or incorrect. Show all your work step by step."""

response = provider.chat([{"role": "user", "content": question}])

print("=" * 60)
print("DEEPSEEK'S PROOF OF THE RACE PROBLEM")
print("=" * 60)
print(response['content'])
print("=" * 60)
print(f"\nTokens: {response['usage']['total_tokens']}")
print(f"Cost: ${response['cost']:.4f}")
