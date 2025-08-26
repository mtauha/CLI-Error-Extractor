from cli_error_tap.registry import get_extractors

def test_python_detect():
    stderr = "Traceback (most recent call last):\n  File \"a.py\", line 1, in <module>\n    raise FileNotFoundError('x')\nFileNotFoundError: x\n"
    ex = [e for e in get_extractors() if getattr(e, "domain", "")=="python"][0]
    assert ex.detect(stderr, "") > 0.9
    out = ex.extract(stderr, "")
    assert "FileNotFoundError" in out.get("root_line","")
