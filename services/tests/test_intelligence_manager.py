import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import aiohttp
from services.intelligence_service.managers.intelligence_manager import (
    IntelligenceManager,
    ChatGPT4oIntelligenceSource,
    ChatGPT35IntelligenceSource
)

@pytest.mark.django_db
class TestIntelligenceManager:
    @pytest.fixture
    def setup(self):
        self.manager = IntelligenceManager()
        self.session = AsyncMock(spec=aiohttp.ClientSession)

    @pytest.mark.asyncio
    @patch.object(ChatGPT4oIntelligenceSource, 'get_post_description')
    async def test_get_intelligence_response_success(self, mock_get_post, setup):
        # Arrange
        expected_response = "Test response"
        mock_get_post.return_value = expected_response

        # Act
        response = await self.manager.get_intelligence_response("test prompt", self.session)

        # Assert
        assert response == expected_response
        mock_get_post.assert_called_once_with("test prompt", self.session)

    @pytest.mark.asyncio
    @patch.object(ChatGPT4oIntelligenceSource, 'get_post_description')
    @patch.object(ChatGPT35IntelligenceSource, 'get_post_description')
    async def test_get_intelligence_response_fallback(self, mock_get_post_35, mock_get_post_4, setup):
        # Arrange
        expected_response = "Fallback response"
        mock_get_post_4.side_effect = Exception("API Error")
        mock_get_post_35.return_value = expected_response

        # Act
        response = await self.manager.get_intelligence_response("test prompt", self.session)

        # Assert
        assert response == expected_response
        mock_get_post_4.assert_called_once()
        mock_get_post_35.assert_called_once()

    @pytest.mark.asyncio
    @patch.object(ChatGPT4oIntelligenceSource, 'get_post_description')
    @patch.object(ChatGPT35IntelligenceSource, 'get_post_description')
    async def test_get_intelligence_response_all_fail(self, mock_get_post_35, mock_get_post_4, setup):
        # Arrange
        mock_get_post_4.side_effect = Exception("API Error")
        mock_get_post_35.side_effect = Exception("API Error")

        # Act
        response = await self.manager.get_intelligence_response("test prompt", self.session)

        # Assert
        assert response == ''
        mock_get_post_4.assert_called_once()
        mock_get_post_35.assert_called_once()
