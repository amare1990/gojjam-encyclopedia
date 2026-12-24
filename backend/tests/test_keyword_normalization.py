from app.routers.keywords import normalize_word


def test_equivalent_ha_series():
    assert normalize_word("ሀገር") == normalize_word("ሐገር")
    assert normalize_word("ሀገር") == normalize_word("ኀገር")


def test_equivalent_sa_series():
    assert normalize_word("ሰላም") == normalize_word("ሠላም")


def test_equivalent_tse_series():
    assert normalize_word("ፀሐይ") == normalize_word("ጸሃይ")
    assert normalize_word("ፀሐይ") == normalize_word("ጸሀይ")


def test_a_and_aa_are_distinct():
    assert normalize_word("ዓይን") != normalize_word("አይን")
    assert normalize_word("ዓ.ም") != normalize_word("አ.ም")


def test_normalization_preserves_original_input():
    original = "ፀሐይ"

    normalized = normalize_word(original)

    assert original == "ፀሐይ"
    assert normalized == "ጸሀይ"


def test_whitespace_and_case_normalization():
    assert normalize_word("  Example   WORD ") == "example word"
