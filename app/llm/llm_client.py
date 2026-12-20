from abc import abstractmethod
class LLMClient():
    @abstractmethod
    # This helps me generate a research plan based on the user's intent so our application engine understands it. 
    async def generate_research_plan(
        self,
        question: str
    ) -> dict:
        """
        Generate a structured research plan
        from the user's financial question.
        """
        pass

    @abstractmethod
    async def generate_research_plan(
        self,
        research_report_context : dict
    ) -> dict:
        """
            Generate a structured research report
            from the generated research report context.
        """
        pass
       