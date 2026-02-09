import time
import sys
from google import genai

# Configuration
API_KEY = "AIzaSyDaJwUpcgRgrJXeH4-xr0_sdyYHdXvbbk4"  # Replace with your actual key
client = genai.Client(api_key=API_KEY)

def generate_sentence(context):
    """Generates the next sentence based on the provided context."""
    prompt = (
        f"Continue this story with exactly one creative and surprising sentence. "
        f"Context: {context}"
    )
    
    try:
        response = client.models.generate_content(
            model="gemini-3-flash-preview", # Using Flash for speed/cost effectiveness
            contents=prompt
        )
        return response.text.strip()
    except Exception as e:
        return f"[Error: {e}]"

def main():
    # Initial seed
    current_sentence = "Byl jednou Shrek."
    print("--- THE NEVER-ENDING CHAIN STORY ---")
    print(f"\nSTART: {current_sentence}", end=" ", flush=True)

    try:
        while True:
            # Generate next part based ONLY on the previous sentence
            next_sentence = generate_sentence(current_sentence)
            
            # Print it inline to look like a continuous paragraph
            print(f"{next_sentence}", end=" ", flush=True)
            
            # Update the context for the next iteration
            current_sentence = next_sentence
            
            # Short pause for dramatic effect and to avoid hitting rate limits too fast
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\n\n--- THE END (User interrupted) ---")

if __name__ == "__main__":
    main()