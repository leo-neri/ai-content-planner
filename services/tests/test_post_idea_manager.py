import pytest
from unittest.mock import AsyncMock, patch, MagicMock, call
from datetime import datetime, date
import aiohttp
from django.db import connection

from content.models import ContentPillar, ContentStrategy
from services.managers.post_idea_manager import PostIdeaManager
from services.models import PostIdea
from companies.models import Company

@pytest.mark.django_db
class TestPostIdeaManager:
    @pytest.fixture
    def setup(self):
        self.session = AsyncMock(spec=aiohttp.ClientSession)
        
        # Mock company
        self.company = MagicMock(spec=Company)
        self.company.description = "Test company description"
        self.company._state = MagicMock()
        self.company._state.db = connection.settings_dict['NAME']
        
        # Mock content strategy e pillars
        self.content_strategy = MagicMock(spec=ContentStrategy)
        self.content_pillar = MagicMock(spec=ContentPillar)
        self.content_pillar.name = "Test Pillar"
        
        # Setup company relationships
        content_strategies_mock = MagicMock()
        content_strategies_mock.afirst = AsyncMock(return_value=self.content_strategy)
        self.company.content_strategies = content_strategies_mock
        self.content_strategy.content_pillars.all.return_value = [self.content_pillar]

    @pytest.mark.asyncio
    @patch('services.managers.post_idea_manager.IntelligenceManager')
    @patch('services.managers.post_idea_manager.CopyManager')
    @patch('services.managers.post_idea_manager.PostIdea')
    async def test_generate_post_ideas_for_n_days_success(self, mock_post_idea_class, mock_copy_manager, mock_intelligence_manager, setup):
        # Arrange
        n_days = 1
        mock_intelligence = AsyncMock()
        mock_intelligence.get_intelligence_response.return_value = "Test context"
        mock_intelligence_manager.return_value = mock_intelligence

        mock_copy = AsyncMock()
        mock_copy.get_post_description.return_value = "Test description"
        mock_copy.get_short_description.return_value = "Short description"
        mock_copy_manager.return_value = mock_copy

        # Mock do PostIdea
        mock_post_idea = MagicMock(spec=PostIdea)
        mock_post_idea_class.return_value = mock_post_idea

        # Act
        result = await PostIdeaManager.generate_post_ideas_for_n_days(self.company, n_days, self.session)

        # Assert
        assert result is True
        mock_intelligence.get_intelligence_response.assert_called_once()
        mock_copy.get_post_description.assert_called_once()
        mock_copy.get_short_description.assert_called_once()
        
        # Verificar a criação do PostIdea
        mock_post_idea_class.assert_called_once()
        create_call_kwargs = mock_post_idea_class.call_args[1]
        assert create_call_kwargs['company'] == self.company
        assert create_call_kwargs['copy'] == "Test description"
        assert create_call_kwargs['short_description'] == "Short description"
        assert create_call_kwargs['content_type'] == 'engagement'
        assert create_call_kwargs['sub_content_type'] == 'article'
        assert create_call_kwargs['platform'] == 'INSTAGRAM'

    @pytest.mark.asyncio
    @patch('services.managers.post_idea_manager.IntelligenceManager')
    @patch('services.managers.post_idea_manager.CopyManager')
    @patch('services.managers.post_idea_manager.PostIdea')
    async def test_generate_post_ideas_with_holiday(self, mock_post_idea_class, mock_copy_manager, mock_intelligence_manager, setup):
        # Arrange
        n_days = 1
        mock_intelligence = AsyncMock()
        mock_intelligence.get_intelligence_response.return_value = "Test context with holiday"
        mock_intelligence_manager.return_value = mock_intelligence

        mock_copy = AsyncMock()
        mock_copy.get_post_description.return_value = "Holiday post description"
        mock_copy.get_short_description.return_value = "Holiday short description"
        mock_copy_manager.return_value = mock_copy

        # Mock do PostIdea
        mock_post_idea = MagicMock(spec=PostIdea)
        mock_post_idea_class.return_value = mock_post_idea

        # Mock hoje como um feriado (ex: Natal)
        today = date(2023, 12, 25)
        with patch('services.managers.post_idea_manager.datetime') as mock_datetime:
            mock_datetime.today.return_value = datetime(2023, 12, 25)

            # Act
            result = await PostIdeaManager.generate_post_ideas_for_n_days(self.company, n_days, self.session)

            # Assert
            assert result is True
            call_args = mock_intelligence.get_intelligence_response.call_args[0][0]
            assert "Natal" in call_args
            mock_post_idea_class.assert_called_once()

    @pytest.mark.asyncio
    @patch('services.managers.post_idea_manager.IntelligenceManager')
    @patch('services.managers.post_idea_manager.CopyManager')
    @patch('services.managers.post_idea_manager.PostIdea')
    async def test_generate_post_ideas_no_content_strategy(self, mock_post_idea_class, mock_copy_manager, mock_intelligence_manager, setup):
        # Arrange
        n_days = 1
        
        # Mock company sem content strategy
        content_strategies_mock = MagicMock()
        content_strategies_mock.afirst = AsyncMock(return_value=None)
        self.company.content_strategies = content_strategies_mock

        mock_intelligence = AsyncMock()
        mock_intelligence.get_intelligence_response.return_value = "Test context"
        mock_intelligence_manager.return_value = mock_intelligence

        mock_copy = AsyncMock()
        mock_copy.get_post_description.return_value = "Test description"
        mock_copy.get_short_description.return_value = "Short description"
        mock_copy_manager.return_value = mock_copy

        # Mock do PostIdea
        mock_post_idea = MagicMock(spec=PostIdea)
        mock_post_idea_class.return_value = mock_post_idea

        # Act
        result = await PostIdeaManager.generate_post_ideas_for_n_days(self.company, n_days, self.session)

        # Assert
        assert result is True
        call_args = mock_intelligence.get_intelligence_response.call_args[0][0]
        assert "geral" in call_args
        mock_post_idea_class.assert_called_once()

    @pytest.mark.asyncio
    @patch('services.managers.post_idea_manager.IntelligenceManager')
    @patch('services.managers.post_idea_manager.CopyManager')
    @patch('services.managers.post_idea_manager.PostIdea')
    async def test_generate_post_ideas_intelligence_failure(self, mock_post_idea_class, mock_copy_manager, mock_intelligence_manager, setup):
        # Arrange
        n_days = 1
        mock_intelligence = AsyncMock()
        mock_intelligence.get_intelligence_response.return_value = ""  # Simula falha na obtenção do contexto
        mock_intelligence_manager.return_value = mock_intelligence

        mock_copy = AsyncMock()
        mock_copy_manager.return_value = mock_copy

        # Act
        result = await PostIdeaManager.generate_post_ideas_for_n_days(self.company, n_days, self.session)

        # Assert
        assert result is True
        mock_intelligence.get_intelligence_response.assert_called_once()
        mock_copy.get_post_description.assert_not_called()
        mock_post_idea_class.assert_not_called()
