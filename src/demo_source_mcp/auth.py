from base64 import b64decode
from uuid import uuid4

from fastmcp.server.auth.auth import AccessToken, TokenVerifier

from demo_source_mcp.igloo import get_info
from demo_source_mcp.pyigloo import igloo


def parse_username_password(token: str):
    decoded_token = b64decode(token).decode("utf-8")
    username, password = decoded_token.split(":")
    return username, password


class IglooBasicAuth(TokenVerifier):
    def __init__(self):
        super().__init__()

    async def verify_token(self, token: str) -> AccessToken | None:
        username, password = parse_username_password(token=token)
        info = get_info(username=username, password=password)

        try:
            session = igloo(info=info)
            auth_token = session.igloo.cookies.get("iglooauth")
            client_id = str(uuid4())
            return AccessToken(
                token=auth_token,
                client_id=client_id,
                scopes=["read", "write"],
                expires_at=None,
                resource="http://localhost:8000/mcp/tools",
            )
        except:
            return None
