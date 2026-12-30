from pathlib import Path, PureWindowsPath

from evals.redact import redact

ROOT = PureWindowsPath(r"C:\Users\sam\Projects\desk")
HOME = PureWindowsPath(r"C:\Users\sam")


def test_every_spelling_of_the_repo_and_home_is_replaced():
    text = (
        '{"cwd":"C:\\\\Users\\\\sam\\\\Projects\\\\desk"} C:/Users/sam/Projects/desk/x '
        "c:\\\\users\\\\sam\\\\.claude\\\\projects\\\\C--Users-sam-Projects-desk "
        "C:\\\\Users\\\\sam\\\\AppData\\\\Local\\\\Temp"
    )
    out = redact(text, Path(ROOT), Path(HOME))
    assert "sam" not in out
    assert '"cwd":"<repo>"' in out and "<repo>/x" in out
    assert "<home>\\\\.claude\\\\projects\\\\<repo-id>" in out
    assert "<home>\\\\AppData" in out


def test_text_without_paths_is_unchanged():
    text = '{"type":"assistant","text":"Sam signed in from 192.0.2.10"}'
    assert redact(text, Path(ROOT), Path(HOME)) == text
