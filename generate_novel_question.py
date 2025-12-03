from src.models.deepseek_speciale import DeepSeekSpecialeProvider
import os
from dotenv import load_dotenv

load_dotenv()
provider = DeepSeekSpecialeProvider(
    api_key=os.getenv('DEEPSEEK_API_KEY'),
    timeout=300
)

prompt = """Create a VERY HARD math question for exceptionally bright primary school students (ages 10-12).

Requirements:
- Use only basic arithmetic and simple logic
- Should be EXTREMELY tricky with counterintuitive answer
- Requires 4-5 steps of careful reasoning
- Include hidden tricks, pattern recognition, or logical traps
- Must have a surprising but clear answer

Difficulty inspirations (but make yours HARDER):
- Multi-constraint optimization problems
- Backwards reasoning puzzles
- Problems where intuitive answer is wrong
- Calendar/time paradoxes
- Problems requiring careful tracking of multiple changing quantities

Create ONE brutally challenging question that would stump most adults."""

response = provider.chat([{"role": "user", "content": prompt}])

print("=" * 60)
print("NOVEL PRIMARY SCHOOL MATH QUESTION")
print("=" * 60)
print(response['content'])
print("=" * 60)
print(f"\nTokens: {response['usage']['total_tokens']}")
print(f"Cost: ${response['cost']:.4f}")
