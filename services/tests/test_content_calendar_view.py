# services/tests/test_content_calendar_view.py

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from unittest.mock import patch, AsyncMock, ANY
from datetime import date, timedelta
from services.models import PostIdea
from companies.models import Company
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib import messages


class ContentCalendarViewTests(TestCase):
    def setUp(self):
        # Configura o cliente de teste
        self.client = Client()

        # Cria um usuário e faz login
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.client.login(username='testuser', password='testpass')

        # Cria uma empresa associada ao usuário
        self.company = Company.objects.create(
            owner=self.user,
            name="Test Company",
            description="Descrição da Test Company",
            sector="TECH",
            size="SMALL",
            mission="Nossa missão",
            main_products_services="Produtos e serviços principais",
            target_audience="Público-alvo",
            target_age_min=18,
            target_age_max=35,
            primary_color="#FF5733",
            secondary_color="#33FF57",
            brand_message="Mensagem da marca",
            brand_voice=3
        )

    def add_messages(self, request):
        """
        Função auxiliar para adicionar mensagens ao contexto do teste.
        """
        if not hasattr(request, '_messages'):
            setattr(request, '_messages', FallbackStorage(request))
        return messages.get_messages(request)

    @patch('services.views.PostIdeaManager.generate_post_ideas_for_n_days', new_callable=AsyncMock)
    def test_get_content_calendar_with_existing_post_ideas(self, mock_generate_post_ideas):
        """
        Testa a requisição GET quando existem ideias de postagens para o mês e ano especificados.
        """
        # Cria algumas PostIdea para o mês atual
        today = date.today()
        PostIdea.objects.create(
            company=self.company,
            date=today,
            content_type='engagement',
            sub_content_type='article',
            short_description='Descrição 1'
        )
        PostIdea.objects.create(
            company=self.company,
            date=today + timedelta(days=1),
            content_type='conversion',
            sub_content_type='newsletter',
            short_description='Descrição 2'
        )

        response = self.client.get(reverse('content_calendar'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'services/content_calendar.html')
        self.assertIn('calendar_data', response.context)
        self.assertIn('list_view', response.context)
        self.assertEqual(len(response.context['list_view']), 2)

    def test_get_content_calendar_with_invalid_month_year(self):
        """
        Testa a requisição GET com parâmetros de mês e ano inválidos.
        """
        response = self.client.get(reverse('content_calendar'), {'month': '13', 'year': 'abcd'})

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'services/content_calendar.html')
        self.assertIn('calendar_data', response.context)
        self.assertIn('current_month', response.context)
        self.assertIn('current_year', response.context)

        # Verifica se o mês e ano caem para os valores atuais
        today = date.today()
        self.assertEqual(response.context['current_month'].month, today.month)
        self.assertEqual(response.context['current_year'], today.year)

    def test_get_content_calendar_without_company(self):
        """
        Testa a requisição GET quando o usuário não possui uma empresa associada.
        """
        # Remove a associação da empresa
        self.company.delete()

        response = self.client.get(reverse('content_calendar'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'services/content_calendar.html')
        self.assertIn('calendar_data', response.context)
        self.assertIn('list_view', response.context)
        self.assertEqual(response.context['calendar_data'], [])
        self.assertEqual(response.context['list_view'], [])

        # Verifica se a mensagem de erro foi adicionada
        storage = self.add_messages(response.wsgi_request)
        messages_list = list(storage)
        self.assertEqual(len(messages_list), 1)
        self.assertEqual(str(messages_list[0]), 'Nenhuma empresa associada a este usuário.')
        self.assertEqual(messages_list[0].level, messages.ERROR)

    @patch('services.views.PostIdeaManager.generate_post_ideas_for_n_days', new_callable=AsyncMock)
    def test_post_generate_post_ideas_success(self, mock_generate_post_ideas):
        """
        Testa a requisição POST para gerar ideias de postagens com sucesso.
        """
        response = self.client.post(reverse('content_calendar'))

        # Verifica se a função assíncrona foi chamada com os argumentos corretos
        mock_generate_post_ideas.assert_awaited_once_with(self.company, 5, ANY)

        # Verifica se a mensagem de sucesso foi adicionada
        storage = self.add_messages(response.wsgi_request)
        messages_list = list(storage)
        self.assertEqual(len(messages_list), 1)
        self.assertEqual(str(messages_list[0]), 'Ideias de posts geradas com sucesso!')
        self.assertEqual(messages_list[0].level, messages.SUCCESS)

    @patch('services.views.PostIdeaManager.generate_post_ideas_for_n_days', new_callable=AsyncMock)
    def test_post_generate_post_ideas_without_company(self, mock_generate_post_ideas):
        """
        Testa a requisição POST quando o usuário não possui uma empresa associada.
        """
        # Remove a associação da empresa
        self.company.delete()

        response = self.client.post(reverse('content_calendar'))

        # Verifica que a função assíncrona não foi chamada
        mock_generate_post_ideas.assert_not_awaited()

        # Verifica se a mensagem de erro foi adicionada
        storage = self.add_messages(response.wsgi_request)
        messages_list = list(storage)
        self.assertEqual(len(messages_list), 1)
        self.assertEqual(str(messages_list[0]), 'Nenhuma empresa associada a este usuário.')
        self.assertEqual(messages_list[0].level, messages.ERROR)

        # Verifica se o contexto contém listas vazias
        self.assertEqual(response.context['calendar_data'], [])
        self.assertEqual(response.context['list_view'], [])

    @patch('services.views.PostIdeaManager.generate_post_ideas_for_n_days', new_callable=AsyncMock)
    def test_post_generate_post_ideas_failure(self, mock_generate_post_ideas):
        """
        Testa a requisição POST quando ocorre uma exceção durante a geração de ideias de postagens.
        """
        # Configura a exceção
        mock_generate_post_ideas.side_effect = Exception("Erro durante a geração")

        response = self.client.post(reverse('content_calendar'))

        # Verifica se a função assíncrona foi chamada com os argumentos corretos
        mock_generate_post_ideas.assert_awaited_once_with(self.company, 5, ANY)

        # Verifica se a mensagem de erro foi adicionada
        storage = self.add_messages(response.wsgi_request)
        messages_list = list(storage)
        self.assertEqual(len(messages_list), 1)
        self.assertIn('Erro ao gerar ideias de posts: Erro durante a geração', str(messages_list[0]))
        self.assertEqual(messages_list[0].level, messages.ERROR)

    @patch('services.views.PostIdeaManager.generate_post_ideas_for_n_days', new_callable=AsyncMock)
    def test_generate_post_ideas_method(self, mock_generate_post_ideas):
        """
        Testa o método generate_post_ideas para garantir que ele chama o PostIdeaManager corretamente.
        """
        # Chama o método POST para gerar ideias
        response = self.client.post(reverse('content_calendar'))

        # Verifica se a função assíncrona foi chamada com os parâmetros corretos
        mock_generate_post_ideas.assert_awaited_once_with(self.company, 5, ANY)

    @patch('services.views.PostIdeaManager.generate_post_ideas_for_n_days', new_callable=AsyncMock)
    def test_build_calendar(self, mock_generate_post_ideas):
        """
        Testa a função build_calendar para garantir que ela constrói o calendário corretamente.
        """
        # Cria PostIdea para diferentes dias
        post_idea_1 = PostIdea.objects.create(
            company=self.company,
            date=date(2024, 4, 27),
            content_type='engagement',
            sub_content_type='article',
            short_description='Engajamento 1'
        )
        post_idea_2 = PostIdea.objects.create(
            company=self.company,
            date=date(2024, 4, 28),
            content_type='conversion',
            sub_content_type='newsletter',
            short_description='Conversão 1'
        )

        response = self.client.get(reverse('content_calendar'), {'month': 4, 'year': 2024})

        self.assertEqual(response.status_code, 200)
        calendar_data = response.context['calendar_data']

        # Verifica se o calendário foi construído corretamente
        # Abril de 2024 começa numa segunda-feira, então a primeira semana pode ter dias do mês anterior
        self.assertTrue(len(calendar_data) >= 4)  # Abril geralmente tem 4 a 5 semanas

        # Verifica se os dias com PostIdeas estão corretos
        for week in calendar_data:
            for day in week:
                if day:
                    if day['date'] == date(2024, 4, 27):
                        self.assertIn(post_idea_1, day['posts'])
                    if day['date'] == date(2024, 4, 28):
                        self.assertIn(post_idea_2, day['posts'])
