import aiohttp
from services.intelligence_service.managers.intelligence_manager import IntelligenceManager


class CalendarManager:
    async def generate_calendar(self, business_description: str, session: aiohttp.ClientSession) -> dict:
        """
        Gera um calendário de conteúdo baseado na descrição do negócio utilizando a API do ChatGPT.

        :param business_description: Descrição do negócio fornecida pelo usuário.
        :param session: Sessão aiohttp para requisições assíncronas.
        :return: Dicionário contendo o calendário de conteúdo.
        """
        prompt = f"Crie um calendário de conteúdo detalhado para as próximas 4 semanas com base na seguinte descrição do negócio: {business_description}."
        intelligence_manager = IntelligenceManager()
        calendar = await intelligence_manager.generate_content_calendar(prompt, session)
        return calendar
