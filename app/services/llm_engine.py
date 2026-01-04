import requests
import json
import os

class LLMEngine:
    def __init__(self):
        self.base_url = os.environ.get('OLLAMA_BASE_URL', 'http://localhost:11434')
        self.model = "llama3.2"

    def chat(self, prompt: str, system_prompt: str = None) -> str:
        url = f"{self.base_url}/api/generate"
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }
        
        if system_prompt:
            payload["system"] = system_prompt

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json().get('response', 'Error: No response from LLM')
        except Exception as e:
            return f"Error communicating with Ollama: {str(e)}"

    def analyze_document_data(self, extracted_text: str) -> dict:
        """
        Asks LLM to extract structured JSON from OCR text.
        """
        system_prompt = """
        You are an expert Indian Tax Assistant. 
        Your task is to extract structured financial data from the provided text (which is from a Form-16 or statement).
        Return purely valid JSON. No markdown, no conversational text.
        
        Structure required:
        {
            "gross_salary": float,
            "exemptions_u_s_10": float,
            "deductions_80c": float,
            "deductions_80d": float,
            "tds_deducted": float
        }
        If a field is not found, set it to 0.
        """
        
        prompt = f"Here is the document text:\n\n{extracted_text}"
        
        response_text = self.chat(prompt, system_prompt)
        
        # Clean up code blocks if present
        clean_json = response_text.replace("```json", "").replace("```", "").strip()
        
        try:
            return json.loads(clean_json)
        except json.JSONDecodeError:
            return {"error": "Failed to parse LLM response", "raw": response_text}
