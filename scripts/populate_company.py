import os
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from social.models import SocialMediaPlatform
from companies.models import Company, CompanySocialMediaAccount
from content.models import ContentGoal, ContentPillar, ContentStrategy


class Command(BaseCommand):
    help = 'Popula o banco de dados com uma empresa fictícia: "Escola de Bairro Humilde" e suas estratégias de conteúdo.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Iniciando a população do banco de dados...'))

        # 1. Criar ou obter plataformas de mídia social
        platforms = [
            {'name': 'INSTAGRAM', 'url': 'https://www.instagram.com/escoladebairrohumilde'},
            {'name': 'FACEBOOK', 'url': 'https://www.facebook.com/escoladebairrohumilde'},
            {'name': 'TWITTER', 'url': 'https://www.twitter.com/escoladebh'},
        ]

        for platform_data in platforms:
            platform, created = SocialMediaPlatform.objects.get_or_create(
                name=platform_data['name'],
                defaults={'url': platform_data['url']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Plataforma criada: {platform.name}"))
            else:
                self.stdout.write(self.style.WARNING(f"Plataforma existente: {platform.name}"))

        # 2. Criar um usuário administrador
        admin_username = 'admin_escola'
        admin_email = 'admin@escoladebairrohumilde.com'
        admin_first_name = 'Admin'
        admin_last_name = 'Escola'
        admin_password = os.environ.get('SEED_ADMIN_PASSWORD', 'change-me')

        admin_user, created = User.objects.get_or_create(
            username=admin_username,
            defaults={
                'email': admin_email,
                'first_name': admin_first_name,
                'last_name': admin_last_name,
            }
        )

        if created:
            admin_user.set_password(admin_password)
            admin_user.is_staff = True
            admin_user.is_superuser = True
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("Usuário administrador criado."))
        else:
            self.stdout.write(self.style.WARNING("Usuário administrador já existe."))

        # 3. Criar a empresa
        empresa_nome = 'Escola de Bairro Humilde'
        empresa, created = Company.objects.get_or_create(
            name=empresa_nome,
            defaults={
                'owner': admin_user,
                'description': 'Uma escola dedicada a fornecer educação de qualidade para a comunidade de bairros humildes.',
                'sector': 'EDU',  # Educação
                'size': 'SMALL',  # 11-50 funcionários
                'mission': 'Proporcionar educação inclusiva e acessível para crianças e jovens da comunidade.',
                'vision': 'Ser referência em educação comunitária, promovendo o desenvolvimento integral dos alunos.',
                'values': 'Inclusão, Respeito, Dedicação, Empatia',
                'main_products_services': 'Educação básica, atividades extracurriculares, suporte psicológico.',
                'target_audience': 'Crianças e jovens de 6 a 18 anos da comunidade local.',
                'target_age_min': 6,
                'target_age_max': 18,
                'primary_color': '#1E90FF',  # Azul-derretido
                'secondary_color': '#32CD32',  # Verde-limão
                'brand_message': 'Educação para Todos',
                'brand_voice': 3,  # Neutro
                'logo': None,  # Adicione um caminho válido se tiver um logo
                'website': 'https://www.escoladebairrohumilde.com',
                'founded_year': 2005,
                'additional_info': 'Localizada no coração da comunidade, a escola oferece diversos programas de apoio.'
            }
        )

        if created:
            self.stdout.write(self.style.SUCCESS(f"Empresa '{empresa_nome}' criada."))
        else:
            self.stdout.write(self.style.WARNING(f"Empresa '{empresa_nome}' já existe."))

        # 4. Criar Content Goals
        content_goals_data = [
            {'name': 'Aumentar o Engajamento',
             'description': 'Aumentar o engajamento dos alunos e da comunidade nas mídias sociais.'},
            {'name': 'Promover Eventos', 'description': 'Divulgar eventos e atividades extracurriculares da escola.'},
            {'name': 'Fortalecer a Marca',
             'description': 'Fortalecer a presença e a reputação da escola na comunidade.'},
        ]

        content_goals = []
        for goal_data in content_goals_data:
            goal, created = ContentGoal.objects.get_or_create(
                name=goal_data['name'],
                defaults={'description': goal_data['description']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Content Goal criado: {goal.name}"))
            else:
                self.stdout.write(self.style.WARNING(f"Content Goal existente: {goal.name}"))
            content_goals.append(goal)

        # 5. Criar Content Pillars
        content_pillars_data = [
            {'name': 'Educação', 'description': 'Conteúdos relacionados às atividades educacionais da escola.',
             'priority': 1},
            {'name': 'Comunidade', 'description': 'Iniciativas e eventos que envolvem a comunidade local.',
             'priority': 2},
            {'name': 'Desenvolvimento Pessoal',
             'description': 'Atividades que promovem o desenvolvimento pessoal dos alunos.', 'priority': 3},
        ]

        content_pillars = []
        for pillar_data in content_pillars_data:
            pillar, created = ContentPillar.objects.get_or_create(
                name=pillar_data['name'],
                defaults={'description': pillar_data['description'], 'priority': pillar_data['priority']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Content Pillar criado: {pillar.name}"))
            else:
                self.stdout.write(self.style.WARNING(f"Content Pillar existente: {pillar.name}"))
            content_pillars.append(pillar)

        # 6. Criar Content Strategies
        content_strategies_data = [
            {
                'posting_frequency': 'WEEKLY',
                'duration': 'ANNUAL',
                'main_challenges': ['Manter a consistência nas postagens',
                                    'Criar conteúdo relevante para a comunidade'],
                'seasonal_events': ['Volta às aulas', 'Festas juninas', 'Formaturas'],
                'hashtags': '#EscolaHumilde #EducaçãoParaTodos',
                'campaigns': 'Campanha de Matrículas 2024',
                'additional_notes': 'Focar em conteúdo que destaque a integração entre alunos e comunidade.'
            },
            # Adicione mais estratégias conforme necessário
        ]

        for strategy_data in content_strategies_data:
            strategy, created = ContentStrategy.objects.get_or_create(
                company=empresa,
                posting_frequency=strategy_data['posting_frequency'],
                duration=strategy_data['duration'],
                defaults={
                    'main_challenges': strategy_data['main_challenges'],
                    'seasonal_events': strategy_data.get('seasonal_events', []),
                    'hashtags': strategy_data.get('hashtags', ''),
                    'campaigns': strategy_data.get('campaigns', ''),
                    'additional_notes': strategy_data.get('additional_notes', ''),
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Content Strategy criada para {empresa.name}"))
                # Associar Content Goals
                strategy.content_goals.set(content_goals)
                # Associar Content Pillars
                strategy.content_pillars.set(content_pillars)
                # Associar Platforms
                strategy.platforms.set(
                    SocialMediaPlatform.objects.filter(name__in=['INSTAGRAM', 'FACEBOOK', 'TWITTER']))
                self.stdout.write(self.style.SUCCESS("Associações de Content Goals, Pillars e Platforms realizadas."))
            else:
                self.stdout.write(self.style.WARNING(f"Content Strategy para {empresa.name} já existe."))

        # 7. Adicionar contas de mídia social para a empresa
        accounts = [
            {
                'platform_name': 'INSTAGRAM',
                'handle': '@escoladebh',
                'followers': 1500,
                'profile_url': 'https://www.instagram.com/escoladebh'
            },
            {
                'platform_name': 'FACEBOOK',
                'handle': 'Escola de Bairro Humilde',
                'followers': 800,
                'profile_url': 'https://www.facebook.com/escoladebh'
            },
            {
                'platform_name': 'TWITTER',
                'handle': '@escoladebh',
                'followers': 300,
                'profile_url': 'https://www.twitter.com/escoladebh'
            },
        ]

        for account_data in accounts:
            try:
                platform = SocialMediaPlatform.objects.get(name=account_data['platform_name'])
                account, created = CompanySocialMediaAccount.objects.get_or_create(
                    company=empresa,
                    platform=platform,
                    defaults={
                        'handle': account_data['handle'],
                        'followers': account_data['followers'],
                        'profile_url': account_data['profile_url'],
                    }
                )
                if created:
                    self.stdout.write(
                        self.style.SUCCESS(f"Conta de mídia social criada: {account.platform.name} - {account.handle}"))
                else:
                    self.stdout.write(self.style.WARNING(
                        f"Conta de mídia social existente: {account.platform.name} - {account.handle}"))
            except SocialMediaPlatform.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f"Plataforma de mídia social '{account_data['platform_name']}' não encontrada."))

        self.stdout.write(self.style.SUCCESS("População do banco de dados concluída."))

Command().handle()