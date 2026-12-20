from app.llm.llm_client import LLMClient
from app.tools.json_extractor import extract_json
import json

class ReportGenerator:
    def __init__(self, llm_client : LLMClient):
        self.llm_client = llm_client

    async def generate_report(self, research_report_context : dict):
        # Prepare prompt
        # Call LLM
        response = await self.llm_client.generate_research_plan(json.dumps(
            research_report_context,
            indent=2,
            default=str
        ))
        # Parse structured output
        json_research_response = extract_json(response.get('response'))
        print(f"JSON Response from the LLM model of research plan : {json_research_response}")
        json_data = json.loads(json_research_response)
        # Validated using Pydantic
        return json_data