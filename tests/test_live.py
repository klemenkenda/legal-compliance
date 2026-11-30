"""Live checks against public endpoints. Run with: uv run pytest -m live"""

import os

import pytest

from legal_compliance_mcp.eurlex import EurLexClient
from legal_compliance_mcp.pisrs import PisrsClient

pytestmark = pytest.mark.live


async def test_pisrs_code_lists_public():
    c = PisrsClient(api_key="")
    data = await c.code_lists()
    assert data
    await c.aclose()


@pytest.mark.skipif(not os.environ.get("PISRS_API_KEY"), reason="PISRS_API_KEY not set")
async def test_pisrs_get_zzrid():
    c = PisrsClient()
    res = await c.get_act("ZAKO7733")
    assert res.get("collection") == "register-predpisov"
    await c.aclose()


async def test_cellar_ai_act_lookup_and_article():
    c = EurLexClient()
    meta = await c.lookup("32024R1689")
    assert meta["found"] and meta["latest_consolidated_version"]
    text = await c.get_text(meta["latest_consolidated_version"], article="2")
    assert text["found"] and "scientific research" in text["text"]
    await c.aclose()
