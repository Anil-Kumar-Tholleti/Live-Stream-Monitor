from backend.app.services.summarizer import truncate_summary


def test_truncate_summary_limits_words():
    summary = " ".join(f"word{i}" for i in range(20))
    truncated = truncate_summary(summary, max_words=15)
    assert len(truncated.split()) == 15


def test_truncate_summary_when_short():
    summary = "breaking weather hits west coast"
    assert truncate_summary(summary, 15) == summary

