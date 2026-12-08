"""crawl.py의 네트워크 없는 부분: 하위 요청 차단, 캐시 이름, 받을 화면 판정, 요청 한도, 차단 신호 (CLAUDE.md 4장)."""

from types import SimpleNamespace

import pytest

from scraper import crawl, pages, paths


@pytest.mark.parametrize("url, rtype, blocked", [
    ("https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js", "script", True),
    ("https://braillebrain.aphtech.org/js/nemeth.js", "script", True),
    ("https://braillebrain.aphtech.org/img/a.png", "image", True),
    ("https://braillebrain.aphtech.org/f.woff2", "font", True),
    ("https://braillebrain.aphtech.org/a.mp3", "media", True),
    ("https://braillebrain.aphtech.org/js/app.js", "script", False),
    ("https://braillebrain.aphtech.org/uebliterary/unit1", "document", False),
])
def test_should_abort(url, rtype, blocked):
    assert crawl.should_abort(SimpleNamespace(url=url, resource_type=rtype)) is blocked


def test_cache_names():
    u = "/uebliterary/practice/1a"
    assert paths.cache_file(u).name == "uebliterary_practice_1a.html"
    assert paths.cache_file(u, "answers").name == "answers_uebliterary_practice_1a.html"
    assert paths.cache_file(u, "choice", 0).name == "answers_uebliterary_practice_1a_choice0.html"
    assert paths.cache_file(u, "reveal").name == "reveal_uebliterary_practice_1a.html"


def test_load_missing_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "RAW", tmp_path)
    with pytest.raises(paths.CacheMissing):
        paths.load("/uebliterary/unit1")


V3 = paths.ROOT / "data" / "raw"


@pytest.mark.parametrize("name, expected", [
    ("uebliterary_unit1.html", []),
    ("uebliterary_unit1reading.html", [("reveal", None)]),
    ("uebliterary_practice_1a.html", [("answers", None)]),
    ("uebfa_audio_Dict_01_A.html", [("reveal", None), ("answers", None)]),
    ("uebfa_practice_01_lp_assessment_a_fieldtrip.html", [("reveal", None)]),
    ("uebliterary_practice_10a.html", [("answers", None), ("choice", 0), ("choice", 1)]),
])
def test_required_screens(name, expected):
    if not (V3 / name).exists():
        pytest.skip("v3 캐시 없음")
    assert crawl.required_screens(pages.content_of((V3 / name).read_text(encoding="utf-8"))) == expected


def test_request_limit():
    s = crawl.Session("C", "1", limit=2)
    s.take()
    s.take()
    with pytest.raises(crawl.LimitReached):
        s.take()


@pytest.mark.parametrize("status, headers", [(429, {}), (403, {}), (503, {"retry-after": "300"})])
def test_block_signals(status, headers):
    job = crawl.PageJob(crawl.Session("C", "1"), "/x")
    with pytest.raises(crawl.Blocked):
        job.check_response(status, headers, "GET /x")


def test_save_refuses_challenge_and_mathjax(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "RAW", tmp_path)
    with pytest.raises(crawl.Blocked):
        crawl.save("/x", "page", None, "<html><title>Just a moment...</title></html>")
    with pytest.raises(crawl.NetworkError):
        crawl.save("/x", "page", None, '<div id="content"><mjx-container></mjx-container></div>')
    crawl.save("/x", "page", None, '<div id="content"><math></math></div>')
    assert (tmp_path / "x.html").exists()


def test_choose_the_braille_sentence_is_choice_question():
    """'Choose the braille sentence that matches this print sentence'도 영문↔점자 객관식이다(사용자 결정 2026-12-08)."""
    from bs4 import BeautifulSoup
    from scraper import pages
    html = """<div id="content"><p>Choose the braille sentence that matches this print sentence.</p>
    <div><fieldset><legend>Can you call me?</legend>
    <input type="radio" name="Question7" id="q7a"><label for="q7a" class="braille">⠠⠉⠀⠽⠦</label>
    <input type="radio" name="Question7" id="q7b"><label for="q7b" class="braille">⠠⠉⠀⠽⠲</label>
    </fieldset></div></div>"""
    qs = pages.choice_questions(BeautifulSoup(html, "lxml").select_one("#content"))
    assert [q["kind"] for q in qs] == ["braille_choice"] and qs[0]["print"] == "Can you call me?"


def test_yesno_prompt_skips_empty_paragraph():
    """브라우저가 정리한 DOM(중첩 <p>가 풀려 빈 <p>가 생김)에서도 Yes/No 문항을 찾는다(Foundation practice/10b)."""
    from bs4 import BeautifulSoup
    from scraper import pages
    html = """<div id="content"><p>Is this math problem brailled correctly for: </p><p>(2+3)(5+6)</p><p></p>
    <div><fieldset><legend class="braille">⠐⠣⠼⠃⠐⠖⠼⠉⠐⠜⠐⠣⠼⠑⠐⠖⠼⠋⠐⠜</legend>
    <input type="radio" name="Question9" id="a"><label for="a"> Yes</label>
    <input type="radio" name="Question9" id="b"><label for="b"> No</label></fieldset></div></div>"""
    qs = pages.choice_questions(BeautifulSoup(html, "lxml").select_one("#content"))
    assert [(q["kind"], q["print"]) for q in qs] == [("yesno", "(2+3)(5+6)")]


def test_print_to_braille_wordings_and_braille_to_print_excluded():
    """영문→점자 문구는 모두 대상, 점자→영문 문구는 제외(사용자 결정 2026-12-08)."""
    from bs4 import BeautifulSoup
    from scraper import pages

    def qs(ask):
        html = f"""<div id="content"><p>{ask}</p><div><fieldset><legend>Labor Day</legend>
        <input type="radio" name="Q" id="a"><label for="a" class="braille">⠠⠇⠁⠃⠕⠗</label>
        <input type="radio" name="Q" id="b"><label for="b" class="braille">⠠⠇⠁⠃⠗</label></fieldset></div></div>"""
        return pages.choice_questions(BeautifulSoup(html, "lxml").select_one("#content"))
    for ask in ("Choose the braille phrase that says:", "Choose the correct braille transcription for:",
                "Choose the contracted braille phrase that matches this print phrase."):
        assert len(qs(ask)) == 1, ask
    for ask in ("Choose the correct print transcription for:", "Choose the print sentence that matches this braille phrase",
                "Choose the best answer to fill in the blank"):
        assert qs(ask) == [], ask


def test_transcribed_correctly_yesno():
    """'Is this math problem transcribed correctly?' Yes/No도 대상(사용자 결정 2026-12-08, Foundation practice/4 Q12)."""
    from bs4 import BeautifulSoup
    from scraper import pages
    html = """<div id="content"><p>Is this math problem transcribed correctly? </p><p>4 = 16÷4</p><p></p>
    <div><fieldset><legend class="braille">⠼⠙⠀⠐⠶⠀⠼⠁⠋⠐⠌⠼⠙</legend>
    <input type="radio" name="Q12" id="a"><label for="a"> Yes</label>
    <input type="radio" name="Q12" id="b"><label for="b"> No</label></fieldset></div></div>"""
    qs = pages.choice_questions(BeautifulSoup(html, "lxml").select_one("#content"))
    assert [(q["kind"], q["print"]) for q in qs] == [("yesno", "4 = 16÷4")]


def test_yesno_prompt_and_print_in_one_paragraph():
    """문구와 영문이 한 <p>에 있으면 영문은 "for:" 뒤다(Foundation practice/10a Q2)."""
    from bs4 import BeautifulSoup
    from scraper import pages
    html = """<div id="content"><p>Is this sentence brailled correctly for: Typical sight is 20/20.</p>
    <div><fieldset><legend class="braille">⠠⠞⠽⠏⠊⠉⠁⠇⠀⠎⠊⠣⠞⠀⠊⠎⠀⠼⠃⠚⠸⠌⠼⠃⠚⠲</legend>
    <input type="radio" name="Question2" id="a"><label for="a"> Yes</label>
    <input type="radio" name="Question2" id="b"><label for="b"> No</label></fieldset></div></div>"""
    qs = pages.choice_questions(BeautifulSoup(html, "lxml").select_one("#content"))
    assert [(q["kind"], q["print"]) for q in qs] == [("yesno", "Typical sight is 20/20.")]


def test_choice_print_keeps_typeform_tags():
    """객관식 영문에도 점자에 서체 기호가 있으면 <b>·<i>·<u>를 남긴다(1장 "서체", Foundation practice/13 Q8)."""
    from bs4 import BeautifulSoup
    from scraper import pages
    html = """<div id="content"><p>Which sentence is brailled correctly for:</p><div><fieldset>
    <legend>I will <strong>not</strong> go to the party!</legend>
    <input type="radio" name="Q8" id="a"><label for="a" class="braille">⠠⠊⠀⠺⠀⠘⠂⠝⠀⠛⠀⠞⠕⠀⠮⠀⠏⠜⠞⠽⠖</label>
    <input type="radio" name="Q8" id="b"><label for="b" class="braille">⠠⠊⠀⠺⠀⠝⠀⠛⠀⠞⠕⠀⠮⠀⠏⠜⠞⠽⠖</label></fieldset></div></div>"""
    q = pages.choice_questions(BeautifulSoup(html, "lxml").select_one("#content"))[0]
    assert pages._choice_print(q, q["choices"][0]) == "I will <b>not</b> go to the party!"
    assert pages._choice_print(q, q["choices"][1]) == "I will not go to the party!"


def test_lost_script_typeform():
    """스크립트 서체 기호는 영문에 나타낼 수 없어 쌍을 버린다(사용자 결정 2026-12-08). \mathbb는 나타난 것으로 본다."""
    from scraper import pages
    assert pages._lost_script("They wrote the title with script.", "⠠⠮⠽⠀⠺⠗⠕⠞⠑⠀⠮⠀⠞⠊⠞⠇⠑⠀⠾⠀⠈⠂⠎⠉⠗⠊⠏⠞⠲")
    assert not pages._lost_script(r"$\mathbb{Z}$", "⠈⠆⠰⠠⠵")
    assert not pages._lost_script("$5", "⠈⠎⠼⠑")


def test_numeric_space_counts_as_word_break():
    # 한 수 안의 공백은 숫자 공백 ⠐+숫자로 적는다(UEB 6.6)
    from scraper.pages import same_word_count
    assert same_word_count("My number is 432 567 4000", "⠠⠍⠽⠀⠝⠥⠍⠃⠻⠀⠊⠎⠀⠼⠙⠉⠃⠐⠑⠋⠛⠐⠙⠚⠚⠚")
    assert same_word_count("SS 009 88 0000", "⠠⠠⠎⠎⠀⠼⠚⠚⠊⠐⠓⠓⠐⠚⠚⠚⠚")
    assert not same_word_count("My number is 432", "⠠⠍⠽⠀⠝⠥⠍⠃⠻⠀⠼⠙⠉⠃")
