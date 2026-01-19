import pytest
from fastmcp.server.auth.auth import AccessToken


class TestAuth:
    async def test_verify_token_fail(self, default_token, mock_auth):
        from demo_source_mcp.auth import IglooBasicAuth

        # Test with invalid token
        verifier = IglooBasicAuth()
        access_token = await verifier.verify_token(token=default_token)

        assert isinstance(access_token, AccessToken)
