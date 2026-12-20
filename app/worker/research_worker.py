import asyncio

from app.llm.llm_instance import llm_huggingface_client
from app.services.research_planner import ResearchPlanner

planner = ResearchPlanner(llm_huggingface_client)

async def run_research(question : str) : 
    plan = await planner.create_plan(question)
    print("Research Plan ");
    print(f"{plan}")

if __name__ == "__main__" :
    asyncio.run(
        run_research(
            "How has Apple's revenue grown over the last 5 years?"
        )
    )