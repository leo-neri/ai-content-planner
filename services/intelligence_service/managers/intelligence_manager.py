import os
import aiohttp
from dotenv import load_dotenv
from services.intelligence_service.managers.intelligence_source import IntelligenceSource

load_dotenv()


class ChatGPT4oIntelligenceSource(IntelligenceSource):
    async def get_post_description(self, prompt: str, session: aiohttp.ClientSession) -> str:
        api_key = os.getenv('OPENAI_API_KEY')
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
        }
        data = {
            'model': 'gpt-4',
            'messages': [
                {"role": "system",
                 "content": "Você é um assistente virtual que ajuda a criar orientações para posts no Instagram."},
                {"role": "user", "content": prompt}
            ],
            'temperature': 0.7,
            'max_tokens': 1500,
            'top_p': 1,
            'frequency_penalty': 0,
            'presence_penalty': 0,
        }

        try:
            async with session.post('https://api.openai.com/v1/chat/completions', headers=headers, json=data) as resp:
                if resp.status == 200:
                    response = await resp.json()
                    guidance = response['choices'][0]['message']['content'].strip()
                    return guidance
                else:
                    error_message = await resp.text()
                    print(f"Erro na API do OpenAI (GPT-4o): {resp.status} - {error_message}")
                    return ''
        except Exception as e:
            print(f"Exceção ao chamar a API do OpenAI (GPT-4o): {e}")
            return ''


class ChatGPT35IntelligenceSource(IntelligenceSource):
    async def get_post_description(self, prompt: str, session: aiohttp.ClientSession) -> str:
        api_key = os.getenv('OPENAI_API_KEY')
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
        }
        data = {
            'model': 'gpt-3.5-turbo',
            'messages': [
                {"role": "system",
                 "content": "Você é um assistente virtual que ajuda a criar orientações para posts no Instagram."},
                {"role": "user", "content": prompt}
            ],
            'temperature': 0.7,
            'max_tokens': 1500,
            'top_p': 1,
            'frequency_penalty': 0,
            'presence_penalty': 0,
        }

        try:
            async with session.post('https://api.openai.com/v1/chat/completions', headers=headers, json=data) as resp:
                if resp.status == 200:
                    response = await resp.json()
                    guidance = response['choices'][0]['message']['content'].strip()
                    return guidance
                else:
                    error_message = await resp.text()
                    print(f"Erro na API do OpenAI (GPT-3.5-turbo): {resp.status} - {error_message}")
                    return ''
        except Exception as e:
            print(f"Exceção ao chamar a API do OpenAI (GPT-3.5-turbo): {e}")
            return ''


class IntelligenceManager:
    def __init__(self, source=None):
        if source is None:
            self.sources = [ChatGPT4oIntelligenceSource(), ChatGPT35IntelligenceSource()]
        else:
            self.sources = [source]

    async def get_intelligence_response(self, prompt: str, session: aiohttp.ClientSession) -> str:
        """
        Método genérico para obter resposta de uma fonte de inteligência.
        """
        for source in self.sources:
            try:
                response = await source.get_post_description(prompt, session)
                if response:
                    return response
            except Exception as e:
                print(f"Erro ao obter resposta da fonte {source.__class__.__name__}: {e}")
                continue
        return ''