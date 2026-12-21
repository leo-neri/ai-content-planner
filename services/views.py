import asyncio
import calendar
from datetime import date
import time
import base64
import requests
from django.http import JsonResponse
from django.views import View
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
import aiohttp
from asgiref.sync import async_to_sync, sync_to_async
from django.conf import settings

from services.copy_service.managers.copy_manager import CopyManager
from services.forms import PostCreationForm
from services.image_service.managers.image_manager import ImageManager
from services.managers.post_idea_manager import PostIdeaManager
from companies.models import Company, CompanySocialMediaAccount
from django.utils import translation
import logging
from canva.canva_manager import CanvaManager

from services.models import PostIdea
from social.models import SocialMediaPlatform

# Configurar o logger
logger = logging.getLogger(__name__)

def get_instagram_handle(company):
    try:
        # Busca a plataforma Instagram
        instagram_platform = SocialMediaPlatform.objects.get(name='INSTAGRAM')
        # Busca a conta do Instagram da empresa
        instagram_account = CompanySocialMediaAccount.objects.get(
            company=company,
            platform=instagram_platform
        )
        return instagram_account.handle
    except (SocialMediaPlatform.DoesNotExist, CompanySocialMediaAccount.DoesNotExist):
        logger.warning(f"Instagram handle not found for company {company.name}")
        return None

class ContentCalendarView(LoginRequiredMixin, View):
    def get(self, request):
        user = request.user
        today = date.today()
        month = request.GET.get('month', today.month)
        year = request.GET.get('year', today.year)
        logger.debug(f"GET request received. User: {user.username}, Month: {month}, Year: {year}")

        try:
            month = int(month)
            year = int(year)
            if not 1 <= month <= 12:
                raise ValueError
            logger.debug(f"Validated month and year: {month}/{year}")
        except ValueError:
            month = today.month
            year = today.year
            logger.warning(f"Invalid month/year provided. Defaulting to current month/year: {month}/{year}")

        try:
            company = user.company.get()
            post_ideas = company.post_ideas.filter(date__year=year, date__month=month).order_by('date')
            logger.info(f"Fetched {post_ideas.count()} post ideas for company '{company.name}' for {month}/{year}")
            calendar_data = self.build_calendar(year, month, post_ideas)
            list_view = self.prepare_list_view(post_ideas)
        except Company.DoesNotExist:
            messages.error(request, 'Nenhuma empresa associada a este usuário.')
            logger.error(f"Company.DoesNotExist: User '{user.username}' has no associated company.")
            calendar_data = []
            list_view = []

        prev_month, prev_year = self.get_previous_month(month, year)
        next_month, next_year = self.get_next_month(month, year)

        # Criar um objeto date para o primeiro dia do mês atual
        try:
            current_month_date = date(year, month, 1)
        except ValueError:
            current_month_date = date(today.year, today.month, 1)

        # Ativar o idioma português
        translation.activate('pt-br')

        context = {
            'calendar_data': calendar_data,
            'current_month': current_month_date,
            'current_year': year,
            'prev_month': prev_month,
            'prev_year': prev_year,
            'next_month': next_month,
            'next_year': next_year,
            'list_view': list_view,
        }

        logger.debug("Rendering content_calendar.html with context.")
        return render(request, 'services/content_calendar.html', context)

    def post(self, request):
        user = request.user
        logger.debug(f"POST request received from user: {user.username}")
        try:
            company = user.companies.get()
            logger.debug(f"Company found for user '{user.username}': {company.name}")
        except Company.DoesNotExist:
            logger.error(f"Company.DoesNotExist: User '{user.username}' has no associated company.")
            messages.error(request, 'Nenhuma empresa associada a este usuário.')
            return render(request, 'services/content_calendar.html', {'calendar_data': [], 'list_view': []})

        try:
            # Chamar a função assíncrona usando async_to_sync
            async_to_sync(self.generate_post_ideas)(company)
            messages.success(request, 'Ideias de posts geradas com sucesso!')
            logger.info(f"Ideas generated successfully for company '{company.name}'.")
        except Exception as e:
            logger.exception(f"Erro ao gerar ideias de posts para a empresa {company.name}: {str(e)}")
            messages.error(request, f'Erro ao gerar ideias de posts: {str(e)}')

        return self.get(request)

    @staticmethod
    async def generate_post_ideas(company):
        async with aiohttp.ClientSession() as session:
            manager = PostIdeaManager()
            await manager.generate_post_ideas_for_n_days(company, 5, session)

    @staticmethod
    def build_calendar(year, month, post_ideas):
        cal = calendar.Calendar(firstweekday=6)
        month_days = cal.itermonthdates(year, month)
        weeks = []
        week = []
        for day in month_days:
            if day.month != month:
                week.append(None)
            else:
                posts = post_ideas.filter(date=day)
                week.append({
                    'date': day,
                    'day_name': day.strftime('%A'),
                    'posts': posts,
                })
            if len(week) == 7:
                weeks.append(week)
                week = []
        if week:
            while len(week) < 7:
                week.append(None)
            weeks.append(week)
        return weeks

    def prepare_list_view(self, post_ideas):
        list_view = []
        for idea in post_ideas:
            list_view.append({
                'date': idea.date,
                'content_type': idea.get_content_type_display(),
                'short_description': idea.short_description,
                'platform': idea.platform,
                'id': idea.id,  # Adiciona o ID para usar no botão
            })
        return list_view

    def get_previous_month(self, month, year):
        if month == 1:
            return 12, year - 1
        else:
            return month - 1, year

    def get_next_month(self, month, year):
        if month == 12:
            return 1, year + 1
        else:
            return month + 1, year


class PostCreationView(LoginRequiredMixin, View):
    def get(self, request, post_idea_id):
        user = request.user
        post_idea = get_object_or_404(PostIdea, id=post_idea_id, company__owner=user)
        
        # Obter o instagram_handle da empresa
        instagram_handle = get_instagram_handle(post_idea.company)
        if not instagram_handle:
            messages.warning(request, 'Conta do Instagram não encontrada para sua empresa. Por favor, configure sua conta do Instagram nas configurações da empresa.')

        # Debug de sessão
        logger.debug(f"Session data: {dict(request.session)}")
        logger.debug(f"Canva Token in session: {'canvaToken' in request.session}")

        # Verificar e atualizar token do Canva se necessário
        canva_token = request.session.get('canvaToken')
        canva_refresh_token = request.session.get('canvaRefreshToken')
        token_expiration = request.session.get('canvaTokenExpiration')
        
        if canva_token and token_expiration:
            current_time = int(time.time())
            if current_time >= token_expiration:
                logger.info("Canva token expired, attempting to refresh")
                try:
                    token_url = "https://api.canva.com/rest/v1/oauth/token"
                    client_credentials = f"{settings.CANVA_CLIENT_ID}:{settings.CANVA_CLIENT_SECRET}"
                    encoded_credentials = base64.b64encode(client_credentials.encode()).decode()

                    headers = {
                        "Authorization": f"Basic {encoded_credentials}",
                        "Content-Type": "application/x-www-form-urlencoded"
                    }

                    token_data = {
                        "grant_type": "refresh_token",
                        "refresh_token": canva_refresh_token
                    }

                    response = requests.post(token_url, headers=headers, data=token_data)
                    if response.status_code == 200:
                        token_data = response.json()
                        request.session['canvaToken'] = token_data['access_token']
                        request.session['canvaRefreshToken'] = token_data['refresh_token']
                        request.session['canvaTokenExpiration'] = int(time.time()) + token_data['expires_in']
                        canva_token = token_data['access_token']
                        logger.info("Successfully refreshed Canva token")
                    else:
                        logger.error(f"Failed to refresh Canva token: {response.text}")
                        request.session.pop('canvaToken', None)
                        request.session.pop('canvaRefreshToken', None)
                        request.session.pop('canvaTokenExpiration', None)
                except Exception as e:
                    logger.error(f"Error refreshing Canva token: {str(e)}")
                    request.session.pop('canvaToken', None)
                    request.session.pop('canvaRefreshToken', None)
                    request.session.pop('canvaTokenExpiration', None)

        # Verificar se o PostIdea possui copys e imagens armazenadas
        needs_copies = not post_idea.copys
        needs_images = not post_idea.images

        if needs_copies or needs_images:
            # Buscar sugestões iniciais
            try:
                async def fetch_initial_suggestions():
                    async with aiohttp.ClientSession() as session:
                        tasks = []
                        if needs_copies:
                            copy_manager = CopyManager()
                            task_copies = copy_manager.get_copys(
                                query=post_idea.short_description,
                                social_media=post_idea.platform,
                                session=session
                            )
                            tasks.append(task_copies)
                        if needs_images:
                            image_manager = ImageManager()
                            task_images = image_manager.get_images(
                                query=post_idea.short_description,
                                session=session,
                                keywords=post_idea.image_keywords if post_idea.image_keywords else None
                            )
                            tasks.append(task_images)
                        results = await asyncio.gather(*tasks)
                        return results

                results = async_to_sync(fetch_initial_suggestions)()
                if needs_copies:
                    copies = results[0][:5]  # Limitar a 5 copys
                    post_idea.copys = copies
                if needs_images:
                    images = results[-1][:10]  # Limitar a 10 imagens
                    # Converter objetos ImageDto para dicionários
                    images_dict = [{'original_url': img.original_url, 'tiny_url': img.tiny_url} for img in images]
                    post_idea.images = images_dict

                # Salvar as alterações no banco de dados
                post_idea.save()
            except Exception as e:
                logger.error(f"Erro ao buscar sugestões iniciais para PostIdea {post_idea.id}: {str(e)}")
                # Opcional: Você pode definir cópias e imagens como listas vazias para evitar erros no template
                if needs_copies:
                    post_idea.copys = []
                if needs_images:
                    post_idea.images = []
                post_idea.save()

        # Inicializar o formulário com dados da PostIdea
        form = PostCreationForm(initial={
            'date': post_idea.date,
            'content_type': post_idea.content_type,
            'sub_content_type': post_idea.sub_content_type,
            'platform': post_idea.platform,
            'short_description': post_idea.short_description,
            'copy': post_idea.copy,
        })

        # Buscar sugestões de copys e imagens armazenadas
        copies = post_idea.copys if post_idea.copys else []
        images = post_idea.images if post_idea.images else []

        # Buscar brand templates do Canva
        canva_designs = []
        if 'canvaToken' in request.session:
            try:
                canva_manager = CanvaManager()
                canva_designs = canva_manager.list_brand_templates(request.session['canvaToken'])
                logger.debug(f"Retrieved Canva brand templates: {canva_designs}")
            except Exception as e:
                logger.error(f"Erro ao buscar brand templates do Canva: {str(e)}")

        context = {
            'form': form,
            'post_idea': post_idea,
            'copies': copies,
            'images': images,
            'canva_designs': canva_designs,
            'is_canva_authenticated': 'canvaToken' in request.session,
            'instagram_handle': instagram_handle,
        }

        # Ativar o idioma português
        translation.activate('pt-br')

        return render(request, 'services/create_post.html', context)

    def post(self, request, post_idea_id):
        user = request.user
        post_idea = get_object_or_404(PostIdea, id=post_idea_id, company__owner=user)

        form = PostCreationForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.company = post_idea.company
            post.save()
            messages.success(request, 'Post criado com sucesso!')
            return redirect('content_calendar')  # Redirecione para a página desejada
        else:
            messages.error(request, 'Erro ao criar o post. Verifique os campos.')
            context = {
                'form': form,
                'post_idea': post_idea,
            }
            return render(request, 'services/create_post.html', context)


class MoreIdeasView(LoginRequiredMixin, View):
    def get(self, request, post_idea_id):
        user = request.user
        post_idea = get_object_or_404(PostIdea, id=post_idea_id, company__owner=user)

        idea_type = request.GET.get('type')  # 'copy', 'image', ou 'all'

        copies, images = [], []

        try:
            async def fetch_more_ideas():
                async with aiohttp.ClientSession() as session:
                    copy_manager = CopyManager()
                    image_manager = ImageManager()

                    if idea_type in ['copy', 'all']:
                        fetched_copies = await copy_manager.get_copys(
                            query=post_idea.short_description,
                            social_media=post_idea.platform,
                            session=session
                        )
                        copies = fetched_copies[:3]  # Limitar a 3 novas copys
                        # Atualizar o PostIdea com as novas copys
                        post_idea.copys.extend(copies)

                    if idea_type in ['image', 'all']:
                        fetched_images = await image_manager.get_images(
                            query=post_idea.short_description,
                            session=session
                        )
                        images = fetched_images[:4]  # Limitar a 4 novas imagens
                        # Converter ImageDto para dicionário antes de armazenar
                        images_dict = [{'original_url': img.original_url, 'tiny_url': img.tiny_url} for img in images]
                        post_idea.images.extend(images_dict)

                # Salvar as alterações no banco de dados
                await sync_to_async(post_idea.save)()
                return copies, images_dict  # Retornar as imagens como dicionários

            copies, images = async_to_sync(fetch_more_ideas)()
        except Exception as e:
            copies, images = [], []
            logger.error(f"Erro ao buscar mais ideias para PostIdea {post_idea.id}: {str(e)}")

        data = {
            'copies': copies,
            'images': images,  # Agora 'images' é uma lista de dicionários
        }

        return JsonResponse(data)
