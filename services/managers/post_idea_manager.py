# services/managers/post_idea_manager.py

import aiohttp
from datetime import datetime, timedelta
from asgiref.sync import sync_to_async
from services.intelligence_service.managers.intelligence_manager import IntelligenceManager
from services.copy_service.managers.copy_manager import CopyManager
from services.image_service.managers.image_manager import ImageManager
from services.models import PostIdea
import json
import holidays
import logging

logger = logging.getLogger(__name__)

class PostIdeaManager:

    @staticmethod
    async def generate_post_ideas_for_n_days(company, n_days: int, session: aiohttp.ClientSession):
        business_description = company.description
        intelligence_manager = IntelligenceManager()
        copy_manager = CopyManager()

        today = datetime.today()
        period_start = today

        # Definir a distribuição de tipos de posts conforme a estratégia (80% engajamento/educativo, 20% conversão)
        total_posts = n_days * 1  # Ajuste conforme a necessidade
        engagement_posts = int(total_posts * 0.8)

        # Incorporar pilares de conteúdo e funil de vendas na lógica de distribuição
        content_strategy = await company.content_strategies.afirst()
        if content_strategy:
            content_pillars = await sync_to_async(list)(content_strategy.content_pillars.all())
        else:
            content_pillars = []
        sales_funnel = ['top', 'middle', 'bottom']  # Etapas do funil

        # Obter datas comemorativas para o ano atual no Brasil
        br_holidays = holidays.Brazil(years=period_start.year)

        # Construir o prompt para todos os dias
        prompts = []
        for day_offset in range(n_days):
            current_day = period_start + timedelta(days=day_offset)
            funnel_stage = sales_funnel[day_offset % len(sales_funnel)]

            if funnel_stage == 'top':
                content_type = 'engagement'
                sub_content_type = 'article'
            elif funnel_stage == 'middle':
                content_type = 'engagement'
                sub_content_type = 'educational'
            else:  # bottom
                content_type = 'conversion'
                sub_content_type = 'promotional'

            # Verificar se é uma data comemorativa
            holiday_name = br_holidays.get(current_day)
            holiday_context = f"Hoje é {holiday_name}. " if holiday_name else ""

            # Selecionar um pilar de conteúdo (se disponível)
            content_pillar = content_pillars[day_offset % len(content_pillars)].name if content_pillars else "geral"

            # Construir o prompt com o contexto completo
            prompt = (
                f"Crie uma orientação para um post de {content_type} ({sub_content_type}) "
                f"para uma empresa que {business_description}. "
                f"O post deve estar relacionado ao pilar de conteúdo '{content_pillar}'. "
                f"{holiday_context}"
                f"O post será publicado em {current_day.strftime('%d/%m/%Y')}. "
                "A orientação deve incluir: tema principal, hashtags sugeridas, e elementos visuais recomendados."
            )

            # Obter a orientação do post usando o IntelligenceManager para contexto geral
            context = await intelligence_manager.get_intelligence_response(prompt, session)
            
            if context:
                # Usar o CopyManager para gerar a descrição do post
                description = await copy_manager.get_post_description(context, session)
                short_description = await copy_manager.get_short_description(description, session)

                # Criar o PostIdea
                post_idea = PostIdea(
                    company=company,
                    date=current_day,
                    content_type=content_type,
                    sub_content_type=sub_content_type,
                    short_description=short_description,
                    copy=description,
                    platform='INSTAGRAM'
                )
                post_idea.save()

        return True
