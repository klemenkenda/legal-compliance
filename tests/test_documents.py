import json
from pathlib import Path
from zipfile import ZipFile

import pytest

from legal_compliance_mcp.documents import DocumentIndex


@pytest.fixture
def index(tmp_path):
    (tmp_path / 'act.md').write_text('Article 1\nScope\nArticle 2\nRules\nANNEX I\nList', encoding='utf-8')
    (tmp_path / 'si.md').write_text('68. člen\nRaziskovanje\n69. člen\nPogoji', encoding='utf-8')
    (tmp_path / 'image.png').write_bytes(b'placeholder')
    with ZipFile(tmp_path / 'guidance.docx', 'w') as archive:
        archive.writestr('word/document.xml', '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Guidance text</w:t></w:r></w:p></w:body></w:document>')
    manifest = {
        'act.md': {'title': 'GDPR base act', 'source': 'celex:32016R0679'},
        'si.md': {'title': 'ZVOP-2 (ZAKO7959, NPB 2)', 'source': 'https://pisrs.si/example'},
        'image.png': {'title': 'Infographic', 'source': 'https://example.org/image'},
        'guidance.docx': {'title': 'Guidance', 'source': 'https://example.org/guidance'},
        '../outside.md': {'title': 'Outside', 'source': 'https://example.org'},
    }
    (tmp_path.parent / 'outside.md').write_text('must not be exposed', encoding='utf-8')
    (tmp_path / '_download_log.json').write_text(json.dumps(manifest), encoding='utf-8')
    return DocumentIndex(tmp_path)


def test_identifiers_search_provenance_and_path_safety(index):
    assert index.search('GDPR')[0]['celex'] == '32016R0679'
    assert index.search('ZAKO7959')[0]['path'] == 'si.md'
    assert index.read('CELEX:32016R0679', article='2')['text'] == 'Article 2\nRules'
    result = index.read('ZAKO7959', article='68')
    assert 'Raziskovanje' in result['text'] and '69.' not in result['text']
    assert result['current_validity_verified'] is False
    assert result['official_link'] == 'https://pisrs.si/example'
    assert index.read('../outside.md')['found'] is False
    assert '../outside.md' not in index.entries
    assert index.read('image.png')['found'] is False
    assert index.read('guidance.docx')['text'] == 'Guidance text'
    assert index.lookup_celex('32016R0679')['in_force'] is None
    assert index.lookup_celex('32016R0679', 'slv') is None


def test_pagination_missing_heading_and_empty_queries(index):
    first = index.read('act.md', max_chars=10)
    second = index.read('act.md', offset=first['next_offset'], max_chars=500)
    assert first['text'] + second['text'] == (index.root / 'act.md').read_text()
    assert index.read('act.md', article='999')['available_articles'] == ['1', '2']
    assert index.read('act.md', annex='I')['text'] == 'ANNEX I\nList'
    with pytest.raises(ValueError):
        index.search(' ')
    with pytest.raises(ValueError):
        index.read('act.md', article='1', annex='I')


async def test_server_prefers_bundle_and_preserves_online_escape_hatch(index, monkeypatch):
    from legal_compliance_mcp import server

    monkeypatch.setattr(server, '_documents', index)
    calls = []

    async def online_lookup(*args):
        calls.append(('lookup', args))
        return {'source': 'online'}

    async def online_text(*args):
        calls.append(('text', args))
        return {'source': 'online'}

    async def online_search(*args):
        calls.append(('search', args))
        return [{'source': 'online'}]

    monkeypatch.setattr(server._eurlex, 'lookup', online_lookup)
    monkeypatch.setattr(server._eurlex, 'get_text', online_text)
    monkeypatch.setattr(server._eurlex, 'search', online_search)
    assert (await server.eurlex_lookup('32016R0679'))['source_kind'] == 'repository_snapshot'
    assert 'Rules' in (await server.eurlex_get_text('32016R0679', article='2'))['text']
    assert (await server.read_local_document('ZAKO7959', article='68'))['found']
    assert (await server.eurlex_search('GDPR'))['source_kind'] == 'repository_snapshot'
    assert not calls  # Bundled laws must work even if no external network is available.
    assert (await server.eurlex_lookup('32016R0679', source='online'))['source'] == 'online'
    assert (await server.eurlex_get_text('32016R0679', language='slv'))['source'] == 'online'
    assert (await server.eurlex_get_text('32016R0679', article='999'))['source'] == 'online'
    assert (await server.eurlex_get_text('32016R0679', source='online'))['source'] == 'online'
    assert (await server.eurlex_get_text('32024R1689'))['source'] == 'online'
    assert len(calls) == 5
    assert (await server.eurlex_search('GDPR', source='online'))['results'][0]['source'] == 'online'
    assert (await server.eurlex_search('GDPR', act_types=['L']))['results'][0]['source'] == 'online'
    assert (await server.eurlex_search('GDPR', year_from=2020))['results'][0]['source'] == 'online'


def test_real_bundled_pdf_articles_and_snapshot_metadata():
    index = DocumentIndex(Path(__file__).resolve().parents[1] / 'resources')
    gdpr = index.read('32016R0679', article='6')
    assert gdpr['found'] and 'Lawfulness of processing' in gdpr['text']
    si = index.read('ZAKO7959', article='68')
    assert si['found'] and '68.' in si['text']
    assert si['current_validity_verified'] is False
    ai = index.lookup_celex('32024R1689')
    assert ai['latest_bundled_consolidated_version'] == '02024R1689-20260727'
    assert ai['latest_consolidated_version'] is None  # Never claim the bundle is up to date.
