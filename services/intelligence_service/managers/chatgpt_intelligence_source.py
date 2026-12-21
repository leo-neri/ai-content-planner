import os
from services.intelligence_service.managers.intelligence_source import IntelligenceSource
from openai import OpenAI
import aiohttp


class ChatGPTIntelligenceSource(IntelligenceSource):
    async def get_post_description(self, business_description: str) -> str:
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        response = await client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Você é um assistente virtual que ajuda a estruturar categorias para um sistema."},
                {"role": "user", "content": f"Pense em 1 palavra-chave, obrigatoriamente em inglês, para um post de mídia social desse negócio: {business_description}."}
            ],
            temperature=1,
            max_tokens=2048,
            top_p=1,
            frequency_penalty=0,
            presence_penalty=0,
            response_format={"type": "text"}
        )
        return response.choices[0].message.content
