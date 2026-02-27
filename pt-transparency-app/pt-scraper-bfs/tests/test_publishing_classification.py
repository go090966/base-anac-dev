import publishing as pub


def test_schema_keys_from_branch_hint():
    assert pub.schema_keys_from_branch_hint("Art. 13") == ["art13"]
    assert pub.schema_keys_from_branch_hint("art13") == ["art13"]
    assert pub.schema_keys_from_branch_hint("art13_report.pdf") == ["art13"]
    assert pub.schema_keys_from_branch_hint("Art. 31") == ["art31"]
    assert pub.schema_keys_from_branch_hint("art4-bis") == ["art4-bis"]
    assert pub.schema_keys_from_branch_hint("Art. 4 bis") == ["art4-bis"]
    assert pub.schema_keys_from_branch_hint("niente") == []


def test_publishing_detect_ext():
    assert pub.detect_ext("https://example.com/file.pdf", "") == "pdf"
    assert pub.detect_ext("https://example.com/file.docx?x=1", "") == "docx"
    assert pub.detect_ext("https://example.com/documents/x/file.pdf/abcdef?t=1", "") == "pdf"
    assert pub.detect_ext("https://example.com/file", "report.xlsx") == "xlsx"
    assert pub.detect_ext("https://example.com/file", "allegato.csv") == "csv"
    assert pub.detect_ext("https://example.com/file", "nessuna estensione") == ""
    assert pub.detect_ext("report.pdf", "") == "pdf"


def test_publishing_schema_keys_fallback():
    assert pub.schema_keys("", "https://example.com/x/art13_report.pdf", "") == ["art13"]
    assert pub.schema_keys("Art. 31", "https://example.com/file.pdf", "") == ["art31"]


def test_is_json_schema():
    assert pub.is_json_schema({"$schema": "http://json-schema.org/draft-07/schema#"}) is True
    assert pub.is_json_schema({"$schema": "https://example.com/other"}) is False
    assert pub.is_json_schema([]) is False


def test_schema_key_from_filename():
    assert pub.schema_key_from_filename("art13-v1.0.0.schema.json") == "art13"
    assert pub.schema_key_from_filename("art4-bis-v1.schema.json") == "art4-bis"
    assert pub.schema_key_from_filename("misc.schema.json") == "misc"


def test_schema_keywords_and_score():
    schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "Art. 13 - Pubbliche amministrazioni",
        "type": "object",
        "properties": {"denominazione": {"type": "string"}, "codice": {"type": "string"}},
        "$defs": {"x": {"type": "object", "properties": {"ufficio": {"type": "string"}}}},
    }
    kws = pub.schema_keywords(schema)
    assert "denominazione" in kws
    assert "ufficio" in kws
    score = pub.compat_score(
        schema_key="art13",
        schema_title=str(schema.get("title")),
        branch_hint="Art. 13",
        url="https://example.com/file.pdf",
        title="Elenco",
        text="Denominazione: Comune di Test",
        keywords=kws,
    )
    assert score >= 60


def test_infer_schema_keys():
    assert pub.infer_schema_keys(branch_hint="", url="https://x/y/file.pdf", title="CV", text="") == ["art13"]
    assert pub.infer_schema_keys(branch_hint="", url="https://x/y/file.pdf", title="x", text="Curriculum vitae di Mario Rossi") == ["art13"]
    assert pub.infer_schema_keys(branch_hint="", url="https://x/y/file.pdf", title="Bilancio", text="Rendiconto finanziario") == []


def test_infer_schema_keys_art31():
    """infer_schema_keys should recognize art31 keywords."""
    assert "art31" in pub.infer_schema_keys(branch_hint="", url="", title="Controlli e rilievi", text="")
    assert "art31" in pub.infer_schema_keys(branch_hint="", url="", title="", text="L'OIV ha validato la relazione sulla performance")
    assert "art31" in pub.infer_schema_keys(branch_hint="", url="", title="", text="Rilievi della Corte dei Conti sull'organizzazione")
    assert "art31" in pub.infer_schema_keys(branch_hint="", url="", title="", text="Organo indipendente di valutazione")


def test_infer_schema_keys_art4bis():
    """infer_schema_keys should recognize art4-bis keywords."""
    assert "art4-bis" in pub.infer_schema_keys(branch_hint="", url="", title="Sintesi pagamenti", text="")
    assert "art4-bis" in pub.infer_schema_keys(branch_hint="", url="", title="", text="Pagamenti del trimestre ai beneficiari")
    assert "art4-bis" in pub.infer_schema_keys(branch_hint="", url="", title="", text="Trasparenza nell'utilizzo delle risorse pubbliche")


def test_infer_schema_keys_multiple():
    """infer_schema_keys can return multiple keys when text is ambiguous."""
    result = pub.infer_schema_keys(
        branch_hint="", url="", title="",
        text="Organigramma e controlli e rilievi dell'ente"
    )
    assert "art13" in result
    assert "art31" in result


def test_compat_score_text_inference_bonus():
    """compat_score should give a bonus when infer_schema_keys matches the schema key from text alone."""
    schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "Art. 31",
        "type": "object",
        "properties": {"controlliERilievi": {"type": "object"}},
    }
    kws = pub.schema_keywords(schema)
    # No art31 in branch_hint/url/title, but text has art31 keywords
    score = pub.compat_score(
        schema_key="art31",
        schema_title="Art. 31",
        branch_hint="",
        url="https://example.com/doc.pdf",
        title="Documento",
        text="Relazione OIV sulla validazione della performance annuale",
        keywords=kws,
    )
    assert score >= 60, f"Expected score >= 60 from text inference + keyword bonus, got {score}"


def test_compat_score_below_threshold_no_match():
    """compat_score should be below threshold when nothing matches."""
    schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "Art. 13",
        "type": "object",
        "properties": {"denominazione": {"type": "string"}},
    }
    kws = pub.schema_keywords(schema)
    score = pub.compat_score(
        schema_key="art13",
        schema_title="Art. 13",
        branch_hint="",
        url="https://example.com/random.pdf",
        title="Documento generico",
        text="Questo è un testo che non ha nulla a che fare con organigrammi o curricula",
        keywords=kws,
    )
    assert score < 60, f"Expected score < 60 for unrelated content, got {score}"


# -----------  _parse_schema_version  -----------

def test_parse_schema_version():
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from api import _parse_schema_version

    assert _parse_schema_version("art13-v2.0.0.schema.json") == ("art13", (2, 0, 0))
    assert _parse_schema_version("art13-v0.0.0.schema.json") == ("art13", (0, 0, 0))
    assert _parse_schema_version("art31-v1.0.0.schema.json") == ("art31", (1, 0, 0))
    assert _parse_schema_version("art4-bis-v1.0.0.schema.json") == ("art4-bis", (1, 0, 0))
    # No version tag → (0,)
    base, ver = _parse_schema_version("something.schema.json")
    assert ver == (0,)
