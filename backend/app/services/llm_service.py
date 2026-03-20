import httpx
from app.core.config import settings
import json

class LLMService:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        # Using Llama 3 as requested
        self.model = "llama3"

    async def generate_json(self, prompt: str) -> dict:
        """
        Calls Ollama (or mocks the response if Ollama is unavailable) 
        and extracts a JSON structure.
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "format": "json"
                    },
                    timeout=60.0 # LLMs can take a while to formulate responses
                )
                response.raise_for_status()
                data = response.json()
                return json.loads(data.get("response", "{}"))
        except Exception as e:
            print(f"Warning: LLM generation failed or Ollama not running locally: {e}")
            print("Returning mocked extraction response for development purposes.")
            
            # Mock behavior based on typical prompts we will send
            if "resume" in prompt.lower():
                return {
                    "skills": [
                        {"name": "Python", "level": "Expert"},
                        {"name": "React", "level": "Intermediate"},
                        {"name": "Data Analysis", "level": "Beginner"}
                    ]
                }
            elif "job description" in prompt.lower():
                return {
                    "required_skills": ["Python", "Machine Learning", "FastAPI"],
                    "nice_to_have": ["Docker", "Neo4j"]
                }
            elif "reasoning" in prompt.lower():
                return {
                    "reasoning": "Machine Learning is a direct prerequisite for the Deep Learning responsibilities mentioned in the JD."
                }
            return {"error": "Mock fallback without specific context"}

llm_service = LLMService()
