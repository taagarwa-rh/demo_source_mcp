import pytest
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport
from fastmcp.exceptions import ToolError
from fastmcp.utilities.tests import run_server_async


@pytest.fixture
async def http_server():
    """Start server in-process for testing."""
    from demo_source_mcp.app import mcp

    async with run_server_async(mcp) as url:
        yield url


class TestHTTPServer:
    async def test_search_tool_mock(self, http_server: str, default_headers: dict[str, str], mock_auth):
        """Test the search tool."""
        transport = StreamableHttpTransport(http_server, headers=default_headers)

        async with Client(transport=transport) as client:
            # Check response to a well formed payload with default limit
            payload = {"query": "Red Hat"}
            response = await client.call_tool("search", payload)
            assert response.structured_content.get("result")
            results = response.structured_content.get("result")
            assert len(results) == 5
            assert isinstance(results[0], dict)

            # Check response to a well formed payload with defined limit
            payload = {"query": "Red Hat", "limit": 1}
            response = await client.call_tool("search", payload)
            assert response.structured_content.get("result") is not None
            results = response.structured_content.get("result")
            assert len(results) == 1
            assert isinstance(results[0], dict)

            # Check that a malformed payload raises an error
            payload = {"hello": "world"}
            with pytest.raises(ToolError):
                response = await client.call_tool("search", payload)

    @pytest.mark.live
    async def test_search_tool_live(self, http_server: str, user_headers: dict[str, str]):
        transport = StreamableHttpTransport(http_server, headers=user_headers)

        async with Client(transport=transport) as client:
            # Check response to a well formed payload with default limit
            payload = {"query": "Red Hat"}
            response = await client.call_tool("search", payload)
            assert response.structured_content.get("result")
            results = response.structured_content.get("result")
            assert len(results) == 5
            assert isinstance(results[0], dict)

            # Check response to a well formed payload with defined limit
            payload = {"query": "Red Hat", "limit": 1}
            response = await client.call_tool("search", payload)
            assert response.structured_content.get("result") is not None
            results = response.structured_content.get("result")
            assert len(results) == 1
            assert isinstance(results[0], dict)

    async def test_get_content_tool(self, http_server: str, default_headers: dict[str, str]):
        """Test the get_content tool."""
        transport = StreamableHttpTransport(http_server, headers=default_headers)

        async with Client(transport=transport) as client:
            # Check response to a well formed payload with object id - Red Hat homepage
            payload = {"id": "5d5352b8-ae63-4b9c-b50e-c966de64ffc8"}
            response = await client.call_tool("get_content", payload)
            assert response.structured_content.get("result") is not None
            results = response.structured_content.get("result")
            assert isinstance(results, str)

            # Check response to a well formed payload with href - Red Hat departments page
            payload = {"href": "/departments"}
            response = await client.call_tool("get_content", payload)
            assert response.structured_content.get("result") is not None
            results = response.structured_content.get("result")
            assert isinstance(results, str)

            # Check response to a well formed payload with href - Edge case: Red Hat homepage
            payload = {"href": "/"}
            response = await client.call_tool("get_content", payload)
            assert response.structured_content.get("result") is not None
            results = response.structured_content.get("result")
            assert isinstance(results, str)

            # Check that a malformed payload raises an error
            payload = {"hello": "world"}
            with pytest.raises(ToolError):
                response = await client.call_tool("get_content", payload)
