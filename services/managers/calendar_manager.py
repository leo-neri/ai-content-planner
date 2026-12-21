
import aiohttp
from services.intelligence_service.managers.intelligence_manager import IntelligenceManager

class ContentCalendarManager:
    async def generate_weekly_calendar(self, company, session: aiohttp.ClientSession) -> dict:
        business_description = company.description
        intelligence_manager = IntelligenceManager()
        prompt = f"Crie um calendário de conteúdo detalhado para a próxima semana para a empresa: {business_description}."
        calendar = await intelligence_manager.generate_content_calendar(prompt, session)
        return calendar
