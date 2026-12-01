from ingestion.loader import load_knowledge_base


def test_loader_reads_front_matter(tmp_path):
    (tmp_path / 'policy.md').write_text('---\ntitle: Travel\nversion: 2\neffective_date: 2026-01-01\n---\n# Meals\nPolicy', encoding='utf-8')
    doc = load_knowledge_base(tmp_path)[0]
    assert doc.metadata['title'] == 'Travel'
    assert doc.metadata['version'] == '2'
    assert doc.metadata['effective_date'] == '2026-01-01'
    assert doc.page_content.startswith('# Meals')
