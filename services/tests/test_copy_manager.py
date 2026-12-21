import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import aiohttp
from services.copy_service.managers.copy_manager import (
    CopyManager,
    ChatGPT4CopySource,
    ChatGPT35CopySource
)

@pytest.mark.django_db
class TestCopyManager:
    @pytest.fixture
    def setup(self):
        self.manager = CopyManager()
        self.session = AsyncMock(spec=aiohttp.ClientSession)

    @pytest.mark.asyncio
    @patch.object(ChatGPT4CopySource, 'get_copy')
    async def test_get_copy_success(self, mock_get_copy, setup):
        # Arrange
        expected_copy = "Test copy"
        mock_get_copy.return_value = expected_copy

        # Act
        copy = await self.manager.get_copy("test query", "instagram", self.session)

        # Assert
        assert copy == expected_copy
        mock_get_copy.assert_called_once_with("test query", "instagram", self.session)

    @pytest.mark.asyncio
    @patch.object(ChatGPT4CopySource, 'get_copy')
    async def test_get_short_description(self, mock_get_copy, setup):
        # Arrange
        expected_description = "Short test description"
        mock_get_copy.return_value = expected_description
        text = "Long text that needs to be summarized"

        # Act
        description = await self.manager.get_short_description(text, self.session)

        # Assert
        assert description == expected_description
        mock_get_copy.assert_called_once()
        assert "Resuma o seguinte texto em até 5 palavras" in mock_get_copy.call_args[0][0]

    @pytest.mark.asyncio
    @patch.object(ChatGPT4CopySource, 'get_copy')
    async def test_get_post_description(self, mock_get_copy, setup):
        # Arrange
        expected_description = "Post description"
        mock_get_copy.return_value = expected_description
        context = "Post context"

        # Act
        description = await self.manager.get_post_description(context, self.session)

        # Assert
        assert description == expected_description
        mock_get_copy.assert_called_once()
        assert context in mock_get_copy.call_args[0][0]

    @pytest.mark.asyncio
    @patch.object(ChatGPT4CopySource, 'get_copy')
    async def test_get_post_descriptions_bulk(self, mock_get_copy, setup):
        # Arrange
        expected_json = '{"posts": [{"description": "Test"}]}'
        mock_get_copy.return_value = expected_json
        context = "Bulk context"

        # Act
        result = await self.manager.get_post_descriptions_bulk(context, self.session)

        # Assert
        assert result == expected_json
        mock_get_copy.assert_called_once()
        assert context in mock_get_copy.call_args[0][0]
        assert "JSON" in mock_get_copy.call_args[0][0]

    @pytest.mark.asyncio
    @patch.object(ChatGPT4CopySource, 'get_copy')
    @patch.object(ChatGPT35CopySource, 'get_copy')
    async def test_get_copy_fallback(self, mock_get_copy_35, mock_get_copy_4, setup):
        # Arrange
        expected_copy = "Fallback copy"
        mock_get_copy_4.side_effect = Exception("API Error")
        mock_get_copy_35.return_value = expected_copy

        # Act
        copy = await self.manager.get_copy("test query", "instagram", self.session)

        # Assert
        assert copy == expected_copy
        mock_get_copy_4.assert_called_once()
        mock_get_copy_35.assert_called_once()
