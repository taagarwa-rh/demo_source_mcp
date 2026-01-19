import logging
import os
from urllib.parse import urljoin

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_access_token
from starlette.requests import Request
from starlette.responses import PlainTextResponse

from demo_source_mcp.auth import IglooBasicAuth
from demo_source_mcp.base import SearchResult
from demo_source_mcp.convert import convert_to_markdown, convert_to_page
from demo_source_mcp.igloo import Igloo

logger = logging.getLogger(__name__)

auth = IglooBasicAuth()

mcp = FastMCP(
    "demo_source_mcp",
    auth=auth,
)


def build_igloo_session() -> Igloo:
    # Get access token
    token = get_access_token()
    if token is None:
        raise ToolError("Missing access token, please double check authorization headers are correct.")

    # Create igloo session
    session_token = token.token
    igloo = Igloo(session_token=session_token)
    return igloo


@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> PlainTextResponse:
    """Check health of the server."""
    return PlainTextResponse("OK")


@mcp.tool
def search(query: str, limit: int = 5) -> list[SearchResult]:
    """
    Search "The Source" for pages relevant to the query.

    This will return a list of search results, each containing at minimum the id, url, and title of the content.
    Other fields that may be returned include the description and keywords in the page.

    Args:
        query (str): The query to search for.
        limit (int): The maximum number of results to return.

    Returns:
        list[SearchResult]: A list of search results. Each result contains the id, url, and title of the content. Other fields may be returned.

    """  # noqa: D407
    # Get igloo session
    igloo = build_igloo_session()

    # Conduct search
    raw_results = igloo.search(query=query, limit=limit)
    search_results = []
    for raw_result in raw_results:
        search_result = SearchResult(
            id=raw_result.get("id"),
            url=urljoin(igloo.endpoint, raw_result.get("href")),
            title=raw_result.get("title"),
            description=raw_result.get("description"),
            keywords=raw_result.get("keywords"),
            last_updated=raw_result.get("modifiedDate"),
        )
        search_results.append(search_result)
    return search_results


@mcp.tool
def get_content(id: str = None, href: str = None) -> str:
    """
    Fetch the content of a given page from "The Source" in an easy-to-understand Markdown format.

    Only one of id or href should be defined. If both are defined, the id will be used.
    If neither is defined, an error will be raised.

    Args:
        id (str, optional): Page ID. Found in search results. Defaults to None.
        href (_type_, optional):
            Page href (url). Found in the content of other pages.
            For example, in "[Finance Department](/departments/finance)", "/departments/finance" is an href.
            Defaults to None.

    Raises:
        ValueError: If neither 'id' nor 'href' is provided.

    Returns:
        str: Content of the page in markdown format.

    """  # noqa: D407
    # Get igloo session
    igloo = build_igloo_session()

    # Get object data based on id or href
    if id is not None:
        object_data = igloo.get_object(object_id=id)
    elif href is not None:
        object_data = igloo.get_object_bypath(path=href)
    else:
        raise ValueError("Either 'id' or 'href' must be provided.")
    page = convert_to_page(object_data=object_data, igloo=igloo)

    # Convert page to markdown
    page = convert_to_markdown(page)
    return page


def check_env():
    """Check required environment variables."""
    # Required Igloo variables
    if not os.getenv("IGLOO_ENDPOINT"):
        raise ValueError("IGLOO_ENDPOINT environment variable is not set.")
    if not os.getenv("IGLOO_API_KEY"):
        raise ValueError("IGLOO_API_KEY environment variable is not set.")
    if not os.getenv("IGLOO_ACCESS_KEY"):
        raise ValueError("IGLOO_ACCESS_KEY environment variable is not set.")
    if not os.getenv("IGLOO_COMMUNITY_KEY"):
        raise ValueError("IGLOO_COMMUNITY_KEY environment variable is not set.")


def main():
    """Run main process."""
    # Check environment
    check_env()

    # Start server
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", 8000))
    mcp.run(transport="http", host=host, port=port)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(name)s - %(message)s")
    main()
