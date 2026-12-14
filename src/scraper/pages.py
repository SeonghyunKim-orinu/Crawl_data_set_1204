"""페이지 유형 판별과 유형별 추출 (CLAUDE.md 3장 카탈로그).

analyze.py(기대 항목 수)와 parse.py(추출)가 같은 규칙을 쓰도록 여기 한곳에 둔다.
수집 원칙: 사이트에서 영문과 점자가 1:1 쌍으로 확인되는 것만 추출한다. 맞출 수 없으면 ValueError로 멈춘다.
"""

import copy
import html as htmllib
import re

from bs4 import BeautifulSoup, NavigableString, Tag

from scraper import sentences

TRANSLATE_LABEL = re.compile(r"Question\d+")  # 옮겨 쓰기 문제. 객관식 보기는 Question3_choice0 같은 형태다


def content_of(html: str) -> Tag:
    # lxml은 HTML5에만 있는 문자 이름(&xutri; &bigcirc;)을 풀지 못하고 글자 그대로 남긴다. 표지 문자(< > &)는 그대로 둔다
    html = re.sub(r"&([A-Za-z][A-Za-z0-9]*);",
                  lambda m: m.group() if m.group(1) in ("lt", "gt", "amp", "quot", "apos") else htmllib.unescape(m.group()),
                  html)
    content = BeautifulSoup(html, "lxml").select_one("#content")
    if content is None:
        raise ValueError("#content가 없음")
    return content


# 첨자 표지: \x01 아래 시작, \x02 끝, \x03 위 시작, \x04 끝
SCRIPT_WORD = re.compile(r"(?:[A-Za-z0-9π+]|\x01[A-Za-z0-9π+\-−]+\x02|\x03[A-Za-z0-9π+\-−]+\x04)+")


# 2026-12-09 사용자 결정(③ A안): 첨자 단어 안의 괄호·연산 기호·화살표도 수식으로 받는다(Al(OH)₃, 2H₂+O₂→, a²=b²)
SCRIPT_WORD_WIDE = re.compile(r"(?:[A-Za-z0-9π+\-−=()→°]|\x01[A-Za-z0-9π+\-−()]+\x02|\x03[A-Za-z0-9π+\-−()]+\x04)+")


def _script_word(word: str) -> str:
    """첨자 표지가 든 단어 하나를 $…$ 하나로 바꾼다. 끝 문장부호·소유격 's, 짝 없는 바깥 괄호는 수식 밖에 둔다."""
    core = word.rstrip(".,;:!?")
    suffix = word[len(core):]
    m = re.search(r"['’]s$", core)
    if m:
        core, suffix = core[:m.start()], core[m.start():] + suffix  # x²'s(문장 속 복수) → $x^{2}$'s
    prefix = ""
    while core.startswith("(") and core.count("(") > core.count(")"):
        prefix, core = prefix + "(", core[1:]       # (5 x 4²) 의 여는 괄호는 앞 낱말 몫이다
    while core.endswith(")") and core.count(")") > core.count("("):
        core, suffix = core[:-1], ")" + suffix      # 4²) 의 닫는 괄호
    if not SCRIPT_WORD_WIDE.fullmatch(core):
        raise ValueError(f"첨자 단어에 다른 문자가 있음: {word!r}")
    tex = re.sub(r"\x01(.*?)\x02", r"_{\1}", core)
    tex = re.sub(r"\x03(.*?)\x04", r"^{\1}", tex).replace("π", r"\pi ").replace("→", r"\rightarrow ").replace("−", "-")
    return prefix + f"${tex.strip()}$" + suffix


def text(el: Tag) -> str:
    """브라우저에 보이는 텍스트. HTML 소스의 개행·들여쓰기는 공백 하나로 접는다.

    MathML 수식은 원저자가 annotation에 적은 TeX 원문을 $…$로 감싸 넣는다(CLAUDE.md 1장 "수식 표기").
    """
    if "$" in el.get_text():  # 원문의 달러 기호($25)는 \$로 표기해 수식 구분자와 구분한다
        el = copy.copy(el)
        for s in el.find_all(string=True):
            if "$" in s and not s.find_parent("math"):
                s.replace_with(s.replace("$", r"\$"))
    scripts = [t for t in el.find_all(["sub", "sup"]) if not t.find_parent("math")]
    if not scripts:
        return _text(el)
    # <math> 밖의 <sub>·<sup>는 첨자가 붙은 단어 하나를 $…$ 하나로 감싼다(CLAUDE.md 3장 "HTML 첨자")
    el = copy.copy(el)
    for t in [t for t in el.find_all(["sub", "sup"]) if not t.find_parent("math")]:
        s = t.get_text().strip()
        prev = t.find_previous(string=True)  # <strong><sup>처럼 감싸여 있어도 바로 앞 글자를 본다
        if t.name == "sup" and s in ("st", "nd", "rd", "th") and prev is not None and prev.rstrip(" ")[-1:].isdigit() and prev[-1:] != " ":
            t.replace_with(s)  # 서수 접미사는 점자에 첨자 표시자가 없어 평문으로 합친다(1st ↔ ⠼⠁⠎⠞)
        elif s and not any(c.isalnum() for c in s) and s not in ("+", "-", "−"):
            t.replace_with(s)  # 첨자 안이 기호뿐(®, ™)이면 마찬가지로 평문으로 합친다
        else:
            a, b = ("\x01", "\x02") if t.name == "sub" else ("\x03", "\x04")
            # 첨자 안 끝의 공백(H<sup>+ </sup>→)은 화면에서 첨자 뒤 띄어쓰기다. 지우면 다음 글자와 붙는다
            t.replace_with(f"{a}{s}{b}" + (" " if t.get_text()[-1:].isspace() else ""))
    return " ".join(_script_word(w) if re.search("[\x01\x03]", w) else w for w in _text(el).split(" "))


def _text(el: Tag) -> str:
    if el.name == "math" or el.find("math"):
        el = copy.copy(el)
        maths = [el] if el.name == "math" else el.find_all("math")
        if el.name == "math":
            wrapper = BeautifulSoup("<span></span>", "lxml").span
            wrapper.append(el)
            el = wrapper
        for m in maths:
            tex = m.find("annotation", attrs={"encoding": "application/x-tex"})
            m.replace_with(f"${clean_tex(tex.get_text())}$" if tex else mathml_to_tex(m))
        # HTML 공백 때문에 수식 뒤 문장부호 앞에 생긴 빈칸을 없앤다("$\angle CDE$ ." → "$\angle CDE$.")
        return re.sub(r"\$ ([.,;:!?])", r"$\1", re.sub(r"\s+", " ", el.get_text()).strip())
    return re.sub(r"\s+", " ", el.get_text()).strip()


# ---- TeX 주석이 없는 MathML → LaTeX. 원저자 TeX가 없을 때만 쓰며, 아래 고정 규칙 밖의 요소·기호는 거부한다 ----
MO_TEX = {"+": "+", "-": "-", "−": "-", "=": "=", "<": "<", ">": ">", "(": "(", ")": ")", "[": "[", "]": "]",
          ",": ",", ".": ".", "/": "/", "?": "?", "×": r"\times", "÷": r"\div", "·": r"\cdot", "±": r"\pm",
          "≤": r"\leq", "≥": r"\geq", "≠": r"\neq", "◻": r"\square", "□": r"\square", "π": r"\pi", "°": r"^\circ",
          "≈": r"\approx", "∞": r"\infty", "%": r"\%", "!": "!", "|": "|", "{": r"\{", "}": r"\}", "′": "'",
          "∩": r"\cap", "∪": r"\cup", "∈": r"\in", "∉": r"\notin", "⊂": r"\subset", "⊆": r"\subseteq",
          "⊃": r"\supset", "⊇": r"\supseteq", "∅": r"\emptyset", "∠": r"\angle", "△": r"\triangle", "◯": r"\bigcirc", "▲": r"\blacktriangle",
          "⊥": r"\perp", "∓": r"\mp", "∥": r"\parallel", "→": r"\rightarrow", "←": r"\leftarrow", "↔": r"\leftrightarrow",
          "⇒": r"\Rightarrow", "⊙": r"\odot", "⨀": r"\bigodot", "∘": r"\circ",
          # 2026-12-09 추가(사용자 결정: 대응표 부족으로 빠진 MathML 쌍 수집). 기호 하나에 표준 LaTeX 명령 하나.
          # 모양만 비슷한 다른 문자(⨯ 벡터곱, ~, 도형 ⬜ ☆ ⬡)는 명령이 갈려 넣지 않는다
          "⋅": r"\cdot", "∡": r"\measuredangle", "√": r"\surd", "…": r"\ldots", "≅": r"\cong", "*": "*",
          "∝": r"\propto", "∴": r"\therefore", "∵": r"\because", ";": ";", "⇀": r"\rightharpoonup",
          "≡": r"\equiv", "∦": r"\nparallel", "⟷": r"\longleftrightarrow", "∀": r"\forall", "∃": r"\exists",
          "⊄": r"\not\subset", "tan": r"\tan", "lim": r"\lim", "∑": r"\sum", "#": r"\#", "″": "''",
          "▵": r"\vartriangle", ":": ":", "∼": r"\sim",
          "⁡": "", "⁢": "", "⁣": "", "⁤": ""}  # 보이지 않는 함수 적용·곱셈·구분·덧셈(대분수 1⁤½) 기호는 출력하지 않는다
# ⑦ 사용자 결정 2026-12-09("있는 기호 그대로 유니코드상에 있으면 수집"): 표준 LaTeX 명령이 하나로 정해지지 않는 MathML 기호는
# 그 유니코드 문자 그대로 영문(기호 표기)에 쓴다. LaTeX 표기 행은 만들지 않는다(write.author_tex_ascii가 None, CLAUDE.md "$…$ 안은 표준 LaTeX만")
AS_IS_SYMBOLS = set("⬜⬡⬢⬠⬚▭◺☆⦝⦦⦜⨯≉℉║") | {"🔲", "🟦"}
# TeX에서 뜻이 있는 ASCII 기호: ~(LaTeX에서 공백이라 LaTeX 행을 막는다), \(집합 차, \backslash), $(통화, latex_currency_conflict)
ASCII_AS_IS = {"~": "~", "\\": r"\backslash ", "$": r"\$"}
MI_TEX = {"α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta", "θ": r"\theta", "λ": r"\lambda",
          "μ": r"\mu", "π": r"\pi", "σ": r"\sigma", "φ": r"\phi", "ω": r"\omega", "Δ": r"\Delta", "Σ": r"\Sigma",
          "Ω": r"\Omega", "sin": r"\sin", "cos": r"\cos", "tan": r"\tan", "log": r"\log", "ln": r"\ln",
          "ρ": r"\rho"}
# 2026-12-09: 기호가 <mi>로 적힌 경우(<mi>∠</mi>, <msup><mn>30</mn><mi>°</mi></msup>)는 <mo>와 같은 표로 바꾼다
MI_SYMBOLS = set(MO_TEX) - set("+-−=<>()[],./|{}!") - {"⁡", "⁢", "⁣", "⁤", "tan", "lim"}

# <mover>·<munder>의 표시 → LaTeX(2026-12-09). 원저자 TeX가 쓴 명령(\overrightarrow, \overline, \overset{⃑})과 같은 꼴
OVER_ACCENTS = {"_": r"\overline", "‾": r"\overline", "¯": r"\overline", "—": r"\overline",
                "→": r"\overrightarrow", "←": r"\overleftarrow", "↔": r"\overleftrightarrow", "⟷": r"\overleftrightarrow",
                "^": r"\hat", "⇀": r"\overset{\rightharpoonup}", "⌒": r"\overset{\frown}"}
LAYOUT_TAGS = ("mphantom", "mpadded", "menclose", "mtable")  # 세로셈·자리 맞춤·취소선(공간 배치, 1:1 쌍이 아니다)


def _mml(node) -> str:
    if not isinstance(node, Tag):
        if node.strip():
            raise ValueError(f"MathML 안의 알 수 없는 텍스트: {node.strip()!r}")
        return ""
    kids = [k for k in node.children if isinstance(k, Tag) or k.strip()]
    name, t = node.name, node.get_text().strip()
    if name in ("math", "mrow", "mstyle", "semantics"):
        return "".join(_mml(k) for k in kids)
    if name in ("mi", "mo") and t in AS_IS_SYMBOLS:
        return t  # 표준 LaTeX 명령이 없는 기호는 유니코드 문자 그대로(⑦, 기호 표기 행만)
    if name in ("mi", "mo") and t in ASCII_AS_IS:
        return ASCII_AS_IS[t]
    if name == "mi" and t in MI_TEX:
        return MI_TEX[t] + " "
    if name == "mi" and t in MI_SYMBOLS:
        cmd = MO_TEX[t]
        return cmd + " " if cmd.startswith("\\") and cmd[1:].isalpha() else cmd
    if name in ("mn", "mi"):
        if not re.fullmatch(r"[A-Za-z0-9.,]+", t):
            raise ValueError(f"MathML <{name}>의 알 수 없는 값: {t!r}")
        return t
    if name == "mo":
        if t not in MO_TEX:
            raise ValueError(f"MathML <mo>의 알 수 없는 기호: {t!r}")
        cmd = MO_TEX[t]
        return cmd + " " if cmd.startswith("\\") and cmd[1:].isalpha() else cmd
    if name == "mtext":
        return r"\text{" + t + "}"
    if name == "mspace":
        return r"\ "
    if name == "mfrac" and len(kids) == 2 and node.get("linethickness", "").strip() in ("0", "0pt", "0px"):
        # 선 없이 쌓은 수(M34): 원소 기호 앞이면 동위원소 질량수·원자번호(¹⁴₆C)이고, 그 밖은 분수가 아니므로 쓰지 않는다
        holder = node.parent if node.parent is not None and node.parent.name == "mstyle" else node
        nxt = holder.find_next_sibling()
        if nxt is not None and nxt.name == "mi" and re.fullmatch(r"[A-Z][a-z]?", nxt.get_text().strip()):
            return "^{" + _mml(kids[0]) + "}_{" + _mml(kids[1]) + "}"
        raise ValueError("선 없이 쌓은 수(linethickness=0)는 분수가 아님")
    if name == "mfrac" and len(kids) == 2:
        return r"\frac{" + _mml(kids[0]) + "}{" + _mml(kids[1]) + "}"
    if name == "msqrt":
        return r"\sqrt{" + "".join(_mml(k) for k in kids) + "}"
    if name in ("msup", "msub") and len(kids) == 2:
        base, script = _mml(kids[0]), _mml(kids[1]).strip()
        # 밑이 한 글자(a, 6, 괄호 `)` 등)면 중괄호 없이 쓴다: (a+b)^{2}, {)}^{2} 꼴 방지(사용자 지적 2026-12-09, Foundation practice/16b)
        b = base.strip()
        base = b if len(b) == 1 else "{" + base + "}"
        if name == "msup" and script.startswith("^"):  # 위첨자 자리의 °는 이미 ^\circ다({360}^{^\circ} 방지)
            return base + script
        return base + ("^" if name == "msup" else "_") + "{" + script + "}"
    # ---- 2026-12-09 추가(사용자 결정: 대응표 부족으로 빠진 MathML 쌍 수집) ----
    if node.find(LAYOUT_TAGS):
        raise ValueError("공간 배치(자리 맞춤·취소선·세로셈)가 든 MathML")
    if name == "mroot" and len(kids) == 2:
        return r"\sqrt[" + _mml(kids[1]).strip() + "]{" + _mml(kids[0]).strip() + "}"
    if name == "mfenced":
        open_, close = node.get("open", "("), node.get("close", ")")
        seps = re.sub(r"\s", "", node.get("separators", ","))
        fence = {"(": "(", ")": ")", "[": "[", "]": "]", "{": r"\{", "}": r"\}", "|": "|"}
        if open_ not in fence or close not in fence or (len(kids) > 1 and not seps):
            raise ValueError(f"MathML <mfenced>의 알 수 없는 괄호: {open_!r} {close!r}")
        body = ""
        for i, k in enumerate(kids):
            if i:
                body += seps[min(i - 1, len(seps) - 1)] + " "
            body += _mml(k).strip()
        return r"\left" + fence[open_] + " " + body + r" \right" + fence[close]
    if name == "mover" and len(kids) == 2:
        mark = kids[1].get_text().strip()
        base = _mml(kids[0]).strip()
        if kids[1].name not in ("mo", "mi") or mark not in OVER_ACCENTS or re.search(r"[|$]|^[-+]", base):
            raise ValueError(f"MathML <mover>의 알 수 없는 표시: {mark!r}")
        cmd = OVER_ACCENTS[mark]
        if cmd == r"\hat" and len(kids[0].get_text().strip()) > 1:
            cmd = r"\widehat"
        return cmd + "{" + base + "}"
    if name in ("munder", "munderover") and len(kids) == (2 if name == "munder" else 3):
        base = _mml(kids[0]).strip()
        if base in (r"\lim", r"\sum"):  # 아래(위) 첨자 자리의 범위(\lim_{x \to 0}, \sum_{i=1}^{n})
            out = base + "_{" + _mml(kids[1]).strip() + "}"
            return out + ("^{" + _mml(kids[2]).strip() + "}" if name == "munderover" else "") + " "
        mark = kids[1].get_text().strip()
        if name == "munder" and kids[1].name == "mo" and mark in ("_", "‾") and not re.search(r"[|$]|^[-+×÷]|^\\(?:times|div)", base):
            return r"\underline{" + base + "}"  # 연산 기호로 시작하는 밑줄(+26 위 가로줄)은 세로셈이다
        raise ValueError(f"MathML <{name}>의 알 수 없는 표시: {mark!r}")
    if name == "mmultiscripts":
        # 동위원소 표기(²³₁₁Na⁺): 밑글자, 뒤 아래·위 첨자, <mprescripts/>, 앞 아래·위 첨자 순서(MathML 3.4.7)
        names = [k.name for k in kids]
        if names.count("mprescripts") != 1:
            raise ValueError("MathML <mmultiscripts>에 mprescripts가 없음")
        cut = names.index("mprescripts")
        post, pre = kids[1:cut], kids[cut + 1:]
        if len(post) not in (0, 2) or len(pre) != 2:
            raise ValueError("MathML <mmultiscripts>의 첨자 수가 맞지 않음")
        tex = "{}^{" + _mml(pre[1]).strip() + "}_{" + _mml(pre[0]).strip() + "}" + _mml(kids[0]).strip()
        if post:
            sub, sup = _mml(post[0]).strip(), _mml(post[1]).strip()
            tex += ("_{" + sub + "}" if sub else "") + ("^{" + sup + "}" if sup else "")
        return tex
    raise ValueError(f"LaTeX로 바꾸는 규칙이 없는 MathML 요소: <{name}>")  # mtable(세로셈) 등


def mathml_to_tex(math: Tag) -> str:
    """맨 바깥의 mtext/mspace는 일반 텍스트로 두고, 나머지 수식 부분만 $…$로 감싼다.
    예: <mfrac>1 2</mfrac><mspace/><mtext>sandwich</mtext> → '$\\frac{1}{2}$ sandwich'
    """
    top = [k for k in math.children if isinstance(k, Tag)]
    if len(top) == 1 and top[0].name in ("mrow", "mstyle", "semantics") and any(
            k.name in ("mtext", "mspace") for k in top[0].find_all(recursive=False)):
        top = [k for k in top[0].children if isinstance(k, Tag)]
    out, buf = [], []
    for k in top:
        if k.name in ("mtext", "mspace"):
            if buf:
                out.append("$" + "".join(buf).strip() + "$")
                buf = []
            out.append(" " if k.name == "mspace" else k.get_text().strip())
        else:
            buf.append(_mml(k))
    if buf:
        out.append("$" + "".join(buf).strip() + "$")
    return re.sub(r"\s+", " ", " ".join(s for s in out if s.strip())).strip()


def clean_tex(tex: str) -> str:
    """annotation TeX 앞뒤의 공백 명령(백슬래시+공백)을 없앤다. 끝에 백슬래시만 남아 닫는 $와 붙는 것을 막는다."""
    return re.sub(r"^(?:\\\s|\s)+|(?:\\\s*|\s)+$", "", tex)


def is_braille(s: str) -> bool:
    return bool(s) and all(0x2800 <= ord(c) <= 0x28FF for c in s)


def words(s: str) -> list[str]:
    """영문은 공백, 점자는 점자 공백(⠀)이나 공백으로 나눈 단어."""
    return [w for w in re.split(r"[\s⠀]+", s) if w]


def section(content: Tag) -> str:
    h1 = content.find("h1")
    return text(h1) if h1 else ""


def next_url(content: Tag) -> str | None:
    return next((a["href"] for a in content.find_all("a") if text(a) == "Next"), None)


def classify(content: Tag) -> str:
    """HTML 구조 신호로 유형을 정한다. 어느 유형에도 맞지 않으면 'unknown'."""
    form = content.find("form")
    if form:
        if content.find("audio") and _text_version(content) is not None:
            return "dictation"
        if _translate_labels(content):
            return "practice"  # 객관식 보기가 섞여 있어도 옮겨 쓰기 문제만 추출한다
        if content.select(".colcontent") and content.select("div.braille"):
            return "assessment" if _passage_pairs(content) else "unknown"
        if content.select("label.braille"):
            if choice_questions(content):
                return "practice"  # 영문↔점자를 묻는 객관식·Yes/No: 보기별 채점으로 정답을 확인한다(U10·U12)
            return "choice_only"  # 점자 보기만 있고 영문 정답이 공개되지 않는 객관식
        return "unknown"
    if content.select(".colcontent") and content.select("div.braille") and re.search(r"Word Count:", content.get_text(), re.I):
        return "reading" if _passage_pairs(content) else "unknown"
    if not content.select(".colcontent") and (_braille_paragraphs(content) or content.select("table.brailletable")):
        try:
            # 점자는 있지만 1:1 쌍이 하나도 없는 페이지(세로셈·그래프 같은 공간 배치, 인쇄 대응이 없는 점자 서식)
            return "lesson" if extract_lesson(content, word_tables=True) else "no_pairs"
        except ValueError:
            return "unknown"
    if content.find("textarea") and not any(is_braille(ch) for ch in content.get_text()):
        return "writing"  # 영문 지문만 있고 점자는 사용자가 입력하는 페이지(수집 대상 아님)
    return "unknown"


def _is_word_table(word_tables, i: int) -> bool:
    """word_tables는 True(모든 표, Foundation Unit 1) 또는 analyst가 지정한 예시 단어 표 번호들이다."""
    return word_tables is True or (not isinstance(word_tables, bool) and i in word_tables)


def expected_count(content: Tag, page_type: str, word_tables=False, sentence_tables: tuple = ()) -> int:
    if page_type == "lesson":
        # 짝이 있는 점자 문단 수 + 표 정책에 따른 표 행 수(단어 표는 칸 수, 문장 표는 1)
        n = len(_paragraph_pairs(content))
        for i, t in enumerate(content.select("table.brailletable")):
            if not _table_pairs(t):
                continue
            if i in sentence_tables or is_sentence_table(t):
                n += 1
            elif _is_word_table(word_tables, i):
                n += sum(1 for td in t.find_all("td") if _is_braille_cell(text(td)))
        n += sum(len(_extra_table_rows(t)) for t in content.select("table.brailletable") if not _table_pairs(t))
        para = _paragraph_pairs(content)
        n += sum(1 for p in content.find_all("p") if id(p) not in para and symbol_name_paragraph(p))
        n += len(_heading_pairs(content))
        return n
    if page_type == "practice":
        return len(_translate_labels(content))
    if page_type in ("reading", "assessment"):
        return len(_passage_pairs(content) or [])
    if page_type == "dictation":
        return len(content.find_all("audio"))
    return 0


def _braille_paragraphs(content: Tag) -> list[Tag]:
    return [p for p in content.find_all("p") if _is_braille_p(p)]  # 수식 변환 없이 판정(규칙 밖 수식이 있어도 멈추지 않게)


def _translate_labels(content: Tag) -> list[Tag]:
    return [l for l in content.select("label.braille") if TRANSLATE_LABEL.fullmatch(l.get("for", ""))]


def _text_version(content: Tag) -> list[str] | None:
    """받아쓰기 페이지의 'Download Text Version of Audio Problems' 버튼에 든 영문 정답 목록."""
    for b in content.find_all("button"):
        m = re.search(r"downloadFile\('[^']*\.txt',\s*'(.*)'\)", b.get("onclick", ""), re.S)
        if m and "Text Version" in text(b):
            return m.group(1).replace("\\'", "'").split("~")  # JS 문자열 이스케이프(\')만 되돌린다
    return None


PUBLISHER_LINE = re.compile(r"^\s*(Publisher|Source)\s*:|www\.|https?://", re.I)


def _passage_pairs(content: Tag) -> list[tuple[str, str]] | None:
    """출판 정보 줄(Publisher: www.gutenberg.org)은 점자에 없을 때가 많다. 단어 수가 같은 제목 점자와 잘못 짝지어지지 않게
    (Assessments 7 The Nose) 그 줄을 빼고 먼저 맞추고, 실패하면(Source: Wikipedia처럼 점자에 있는 경우) 모든 문단으로 맞춘다."""
    prints = [t for p in content.select(".colcontent p") if (t := text(p))]
    without = [t for t in prints if not PUBLISHER_LINE.search(t)]
    return (_passage_pairs_with(content, without) if without != prints else None) or _passage_pairs_with(content, prints)


def _join_hyphen_lines(brailles: list[str]) -> list[str]:
    """줄 끝 붙임표로 나뉜 단어를 다시 잇는다(사용자 결정 2026-12-14, Assessments 7 To Build a Fire `⠑⠜⠹⠤` / `⠃⠁⠝⠅`).

    점자 줄이 글자에 붙은 붙임표 `⠤`(UEB 7.2 hyphen)로 끝나면 화면 폭 때문에 단어가 다음 줄로 넘어간 것이다.
    공백 없이 다음 줄에 붙인다. 대시 `⠠⠤`(UEB 7.2)와 빼기 `⠐⠤`(UEB 3.17)는 붙임표가 아니라 그대로 둔다.
    점자 셀은 바꾸지 않고 줄 사이 공백만 넣지 않는다."""
    out: list[str] = []
    glue = False
    for b in brailles:
        if glue and out:
            out[-1] = out[-1] + b.lstrip("⠀")
        else:
            out.append(b)
        t = out[-1].rstrip("⠀")
        glue = len(t) > 1 and t.endswith("⠤") and t[-2] not in "⠠⠐⠀"
        if glue:
            out[-1] = t
    return out


def _passage_pairs_with(content: Tag, prints: list[str]) -> list[tuple[str, str]] | None:
    """Answers 문단과 점자 덩어리(div.braille)를 단어 수로 맞춘다.

    점자 덩어리는 문단 하나이거나 화면 폭으로 나뉜 줄이다. 영문 문단마다 단어 수가 같아질 때까지
    점자 덩어리를 차례로 묶고, 모든 점자를 남김없이 썼을 때만 성공이다.
    점자에 없는 제목 줄(h1과 같은 첫 문단)은 한 번만 건너뛸 수 있다. 맞출 수 없으면 None.
    """
    brailles = _join_hyphen_lines([text(d) for d in content.select("div.braille")])
    if not brailles or not prints:
        return None
    bw = [len(words(b)) for b in brailles]
    pw = [len(words(p)) for p in prints]

    # 영문 문단 i 이후와 점자 덩어리 j 이후를 맞추는 방법을 모두 센다. 영문 문단은 점자에 없을 수 있어
    # 건너뛸 수 있지만(제목, 'Publisher: …' 같은 줄) 최대 MAX_SKIP개까지다. 점자는 하나도 남기면 안 된다.
    MAX_SKIP = 2
    memo = {}

    def solve(i, j, skips):
        """(방법 수, 그중 하나의 짝 목록). 방법이 둘 이상이면 어느 짝이 맞는지 알 수 없다."""
        if i == len(prints):
            return (1, []) if j == len(brailles) else (0, None)
        key = (i, j, skips)
        if key in memo:
            return memo[key]
        count, best = 0, None
        if skips < MAX_SKIP:
            n, pairs = solve(i + 1, j, skips + 1)
            count, best = count + n, best or pairs
        got, k = 0, j
        while k < len(brailles) and got < pw[i]:
            got += bw[k]
            k += 1
            if got == pw[i]:
                n, pairs = solve(i + 1, k, skips)
                if n:
                    count, best = count + n, best or [(prints[i], " ".join(brailles[j:k])), *pairs]
        memo[key] = (count, best)
        return memo[key]

    title = section(content).lower()
    has_title = title.startswith(prints[0].lower())

    # ① 건너뛰기 없이  ② 페이지 제목(h1)과 같은 첫 문단만 빼고  ③ 최대 2개 문단을 건너뛰되 방법이 딱 하나일 때
    for start, skips_allowed in [(0, 0), (1, 0), (0, 1), (0, 2)]:
        if start and not has_title:
            continue
        memo.clear()
        MAX_SKIP = skips_allowed
        n, pairs = solve(start, 0, 0)
        if n == 1 and pairs:
            return pairs
        if n > 1:
            break  # 맞추는 방법이 여럿이면 어느 쪽이 맞는지 알 수 없다

    # ④ 문장 끝 맞춤: 앞쪽의 문장부호 없는 문단(제목·저자·출판 정보)은 점자 덩어리 하나와 단어 수가 같으면 쌍,
    #    아니면 점자에 없는 줄로 보고 건너뛴다. 나머지 문단은 양쪽 문장 끝의 개수·종류가 모두 같을 때 문단별로 나눈다.
    i = j = 0
    head, skipped = [], 0
    while i < len(prints) and not sentences.PRINT_END.search(prints[i]):
        if j < len(brailles) and pw[i] == bw[j]:
            head.append((prints[i], brailles[j]))
            j += 1
        else:
            skipped += pw[i]
        i += 1
    if i < len(prints) and j < len(brailles):
        body = sentences.align_paragraphs(prints[i:], " ".join(brailles[j:]))
        # 건너뛴 제목 줄이 실은 점자 첫 문단 앞에 붙어 있으면(Assessments 7 short07F), 점자 첫 문단이 그 단어 수만큼 길다.
        # 점자에만 제목이 있는 쌍이 되므로 골든 원칙상 버린다
        if body and skipped and len(words(body[0][1])) - len(words(body[0][0])) >= skipped:
            return None
        if body:
            return head + body

    # ⑤ 단어 수가 안 맞아도, 제목을 빼면 영문이 한 문단뿐인 지문은 그 문단과 남은 점자 전체가 쌍이다(Answers가 지문 하나)
    body, rest = prints, brailles
    if len(prints) == 2 and title.startswith(prints[0].lower()):
        body = prints[1:]
        if bw[0] == pw[0]:
            rest = brailles[1:]
        elif len(brailles) == 1:
            # 영문 제목은 뺐는데 점자는 제목과 본문이 한 덩어리라 점자에 제목이 있는지 알 수 없다(Assessments 7 short07F).
            # 점자에만 제목이 붙은 쌍이 될 수 있어 골든 원칙상 버린다
            return None
    if len(body) == 1 and rest:
        return ([(prints[0], brailles[0])] if rest is not brailles else []) + [(body[0], " ".join(rest))]
    return None


# ---- 유형별 추출: [(print, braille), ...] ----

def _is_braille_p(el) -> bool:
    return isinstance(el, Tag) and el.name == "p" and is_braille("".join(el.get_text().split()))


def _paragraph_pairs(content: Tag) -> dict[int, tuple[str, str]]:
    """점자 문단과 그 바로 앞 형제(영문 <p> 또는 <math>)의 쌍. 키는 점자 문단의 id(문서 순서 정렬용).

    점자 문단이 위아래로 이어진 블록(세로셈 같은 공간 배치)은 영문 쌍이 없으므로 제외한다.
    """
    pairs = {}
    for p in content.find_all("p"):
        if p.find_parent("table"):
            continue
        if not _is_braille_p(p):
            # 한 <p> 안에 영문 줄과 점자 줄이 <br>로 나뉜 배치(Foundation 5a `Bob makes a pass; we score.<br>⠠⠃⠕⠃…`,
            # 4 `|||||   |||<br>⠸⠸⠸⠸⠸⠀⠸⠸⠸`)는 영문 바로 뒤에 점자가 붙은 쌍이다(사용자 결정 2026-12-08)
            split = _split_print_braille(p)
            if split is not None and (print_text := _check_pair(*split)):
                pairs[id(p)] = (print_text, split[1])
            continue
        prev, nxt = p.find_previous_sibling(), p.find_next_sibling()
        if _is_braille_p(prev):
            continue  # 점자 블록의 둘째 줄 이하
        braille = text(p)
        if _is_braille_p(nxt) and (block := _block_pairs(p)) is not None:
            pairs.update(block)  # 영문 N개 다음 점자 N개가 순서대로 짝인 배치(Foundation 19a, 11a)
            continue
        if _is_braille_p(nxt):
            # 화면 폭 때문에 한 문장의 점자가 2~3줄의 <p>로 나뉜 경우: 줄을 이어 앞 영문 문장과 짝짓는다(Foundation 7b).
            # 더 긴 블록이나 영단어가 없는 영문(세로셈 같은 공간 배치)은 쌍이 아니다
            run = [p]
            while _is_braille_p(run[-1].find_next_sibling()):
                run.append(run[-1].find_next_sibling())
            eng = pages_text_safe(prev) if prev is not None and prev.name == "p" and not prev.select(".braille") else ""
            if len(run) > 3 or not re.search(r"[a-z]{2,}", re.sub(r"(?<!\\)\$.*?(?<!\\)\$", "", eng)):
                continue
            if (split := _passage_split(prev, run)) is not None:
                pairs.update(split)  # 서체 구절 + 나머지 글(Foundation 13a 인용문 + 저자 이름)
                continue
            # 줄 끝에 이미 점자 공백이 있으면 이음 공백과 겹쳐 ⠀⠀가 된다(7b `⠕⠗⠀` + `⠏⠻⠓`). 줄 사이는 공백 하나다
            braille = "⠀".join(text(x).strip("⠀") for x in run)
        print_text = _check_pair(prev, braille)
        if print_text:
            pairs[id(p)] = (print_text, braille)
    return pairs


ANGLE_BRACKETS = {"‹": "<", "›": ">"}
PASSAGE_TAGS = {"em": "⠨", "i": "⠨", "strong": "⠘", "b": "⠘", "u": "⠸"}


def _passage_split(prev, run: list) -> dict[int, tuple[str, str]] | None:
    """영문 <p>가 '서체 태그 하나 + 나머지 글'이고 점자가 두 줄이며 첫 줄이 그 서체의 구절 전체
    (구절 기호 `⠨⠶` … 종료 기호 `⠨⠄`, UEB 9.4)이면 서체 부분 ↔ 첫 줄, 나머지 글 ↔ 둘째 줄의 두 쌍(사용자 결정 2026-12-09,
    Foundation 13a `<em>Love the life you live. …</em> Bob Marley`). 두 쌍 모두 본문 쌍 규칙을 통과할 때만 쓴다."""
    if len(run) != 2 or prev is None or prev.name != "p" or prev.select(".braille"):
        return None
    kids = [k for k in prev.children if not (isinstance(k, str) and not k.strip())]
    if len(kids) != 2 or not isinstance(kids[0], Tag) or kids[0].name not in PASSAGE_TAGS or isinstance(kids[1], Tag):
        return None
    first, second = text(run[0]).strip("⠀"), text(run[1]).strip("⠀")
    mark = PASSAGE_TAGS[kids[0].name]
    if not (first.startswith(mark + "⠶") and first.endswith(mark + "⠄")):
        return None
    holders = []
    for part in (kids[0], kids[1]):
        h = BeautifulSoup("<p></p>", "lxml").p
        h.append(copy.copy(part))
        holders.append(h)
    out = {}
    for h, el, b in zip(holders, run, (first, second)):
        print_text = _check_pair(h, b)
        if not print_text:
            return None
        out[id(el)] = (print_text, b)
    return out


def _check_pair(prev, braille: str) -> str | None:
    """점자 문단 앞 형제 prev(영문 <p> 또는 <math>)가 점자 braille과 1:1 쌍이면 영문, 아니면 None(3장 "본문 쌍 규칙")."""
    try:
        if prev is not None and _untagged_before_math(prev):
            return None  # 수식 앞의 태그 없는 글(Carbon-14: <math>, Plus/minus<br><math>)은 점자에 있는지 알 수 없다
        if prev is not None and prev.find("del"):
            return None  # 취소선(tally mark의 다섯째 막대)은 영문 글자로 나타낼 수 없다(M31)
        if prev is not None and _lost_underline(prev, braille):
            return None  # 밑줄 위치가 뜻인데 점자에 UEB 밑줄 기호가 없어 <u> 태그로 남길 수 없다(M33, Nemeth 15 5<u>89</u>)
        if prev is not None and (prev.name == "math" or (prev.name == "div" and _only_math(prev))):
            print_text = text(prev)  # annotation의 TeX, 없으면 MathML 구조를 고정 규칙으로 LaTeX로
        elif prev is not None and prev.name == "p" and not prev.select(".braille") and text(prev):
            print_text = text(prev)
            # 약자 단원은 '실제 문장 → 약자 설명 줄(점자 약자를 글자로 풀어 쓴 것) → 점자' 순서다.
            # 바로 앞 줄이 그 앞 문장의 약자 표기면 실제 문장을 영문으로 쓴다.
            # 예: "The first grade children wrote letters to him." / "The fst grade chn wrote lrs to hm."
            prev2 = prev.find_previous_sibling()
            if prev2 is not None and prev2.name == "p" and not prev2.select(".braille") and text(prev2):
                root = prev.find_parent(id="content")
                if is_abbreviation_of(print_text, text(prev2), shortform_map(root) if root else None):
                    print_text = text(prev2)
                elif looks_like_variant(print_text, text(prev2)):
                    return None  # 설명 줄인지 실제 문장인지 확정할 수 없다(예: "xs" ↔ "its"). 골든 원칙상 버린다
        else:
            return None
    except ValueError:
        return None  # 규칙 밖의 수식(모르는 기호, 세로셈 표)은 쌍으로 쓰지 않는다
    if not print_text:
        return None
    if not same_word_count(print_text, braille):
        return None  # 설명문이나 기호 이름(예: "Capital Letter" ⠠)은 전사 쌍이 아니다. excluded_pairs()가 보고한다
    if _conjunction_mismatch(print_text, braille) or _single_math_mismatch(print_text, braille) \
            or _braille_has_extra_words(print_text, braille):
        return None  # 두 점자 예시 사이의 접속어(or), 점자에만 있는 글(x̄ is the mean of x, Solve … for z)
    if TYPEFORM.search(braille) and prev is not None and prev.name == "p":
        print_text = text_with_typeform(prev, braille) or print_text  # 서체 기호가 있으면 영문에 <b>·<i>·<u>(U13)
        # Nemeth 서체가 영문 태그로 다 나타나지 않으면(사이트 강조 span 등, M36) 골든 원칙상 버린다.
        # ⠨⠼는 # 기호이기도 하므로 영문의 # 수만큼 빼고 센다(x#y ↔ ⠭⠨⠼⠽)
        nemeth_marks = len(NEMETH_TYPEFORM.findall(braille)) - print_text.count("#")
        if nemeth_marks > 0 and nemeth_marks != len(re.findall(r"<[bi]>", print_text)):
            return None
    if _lost_script(print_text, braille):
        return None
    if is_cell_pattern(braille):
        return None  # 셀 위치를 보여 주는 서식 예시 점자(⠿⠿⠿)는 영문 문장의 점자가 아니다(M39)
    return print_text


def _split_print_braille(p: Tag):
    """<p>가 '영문 … <br> 점자 …' 한 쌍이면 (영문만 담은 임시 <p>, 점자 문자열), 아니면 None.
    <br>은 하나이고, 앞쪽에는 점자가 없고 영문 글자가 있으며, 뒤쪽은 점자뿐이어야 한다."""
    brs = p.find_all("br", recursive=False)
    if len(brs) != 1:
        return None
    kids = list(p.children)
    i = kids.index(brs[0])
    before, after = kids[:i], kids[i + 1:]
    after_text = "".join(k.get_text() if isinstance(k, Tag) else str(k) for k in after)
    before_text = "".join(k.get_text() if isinstance(k, Tag) else str(k) for k in before)
    if not after_text.strip() or not is_braille("".join(after_text.split())):
        return None
    if not before_text.strip() or re.search("[⠀-⣿]", before_text):
        return None
    fake = BeautifulSoup("<p></p>", "lxml").p
    for k in before:
        fake.append(copy.copy(k))
    holder = BeautifulSoup("<p></p>", "lxml").p
    for k in after:
        holder.append(copy.copy(k))
    return fake, text(holder)


def is_cell_pattern(braille: str) -> bool:
    """⠿만 있거나, 모든 단어가 같은 칸을 4번 이상 반복한 덩어리인 점자(서식 예시, M39)."""
    ws = words(braille)
    return bool(ws) and (all(set(w) == {"⠿"} for w in ws) or all(len(w) >= 4 and len(set(w)) == 1 for w in ws))


def _block_pairs(first: Tag) -> dict[int, tuple[str, str]] | None:
    """영문 <p> N개(N≥2) 바로 뒤에 점자 <p> 정확히 N개가 이어지면 i번째끼리 짝짓는다(M32).
    줄마다 단어 수가 모두 맞을 때만 쓰고, 하나라도 안 맞으면 None(골든)."""
    run = [first]
    while _is_braille_p(run[-1].find_next_sibling()):
        run.append(run[-1].find_next_sibling())
    eng = []
    el = first.find_previous_sibling()
    while (el is not None and el.name == "p" and not el.select(".braille") and not _is_braille_p(el)
           and pages_text_safe(el) and len(eng) < len(run)):
        eng.insert(0, el)
        el = el.find_previous_sibling()
    if len(run) < 2 or len(eng) != len(run):
        return None
    if el is not None and el.name == "p" and not el.select(".braille") and not _is_braille_p(el) and pages_text_safe(el):
        return None  # 영문이 N개보다 많으면 어느 줄부터 짝인지 알 수 없다
    pairs = {}
    for e, b in zip(eng, run):
        pt, bt = text(e), text(b)
        if (not same_word_count(pt, bt) or e.find("del") or _lost_underline(e, bt) or _untagged_before_math(e)
                or is_cell_pattern(bt)):
            return None
        pairs[id(b)] = (pt, bt)
    return pairs


TEX_RELATIONS = re.compile(r"[=<>\s]|\\ |\\(?:leq?|geq?|neq?|approx|equiv|cong|sim|to|[Rr]ightarrow|[Ll]eftrightarrow|Leftarrow|leftarrow|subset|supset|subseteq|supseteq|in|notin|perp|parallel)(?![A-Za-z])")


def _single_math_mismatch(print_text: str, braille: str) -> bool:
    """영문이 `$…$` 수식 하나뿐이고 TeX에 공백·관계 기호가 없는데 점자가 두 단어 이상이면 True(M27, x̄ ↔ x̄ is the mean of x)."""
    m = re.fullmatch(r"\$([^$]+)\$", print_text.strip())
    # Nemeth 전환 기호(⠸⠩ … ⠸⠱)는 영문에 대응하는 글자가 없으므로 세지 않는다(Nemeth 20 Al(OH)₃ ↔ ⠸⠩⠀⠠⠁⠇⠷…⠀⠸⠱)
    return bool(m) and not TEX_RELATIONS.search(m.group(1)) and len([w for w in words(braille) if not _is_nemeth_switch(w)]) != 1


def _braille_has_extra_words(print_text: str, braille: str) -> bool:
    """단어 수 검사를 건너뛰는 쌍(수식·숫자 영문)에서 점자에 영문에 없는 대문자 단어가 있으면 True(M27 보강).
    예: `\frac{1}{x} = …` ↔ `⠠⠎⠕⠇⠧⠑ …`(Solve). 영문에 대문자가 없을 때만 본다(검사용, 데이터는 만들지 않는다)."""
    skipped = "$" in print_text or bool(re.search(r"\d", print_text) and re.search(r"[=+×÷<>≤≥≠∙·−]", print_text))
    # 수식 안의 대문자도 영문 대문자로 센다(TeX 명령 이름만 뺀다). 빼고 보면 Set A, H₂O의 대문자를 놓친다(M35)
    if not skipped or re.search(r"[A-Z]", re.sub(r"\\[A-Za-z]+", "", print_text)):
        return False
    # ⠠⠄⠸·⠠⠄⠨는 두 단어 이상의 Nemeth 굵게·기울임 여는 기호다(Nemeth 2022 2장 표 "Typeform Indicators for Words"). 대문자 단어가 아니다
    return any(re.fullmatch(r"⠠[⠁-⠿]{2,}[⠲⠂⠆⠒⠖⠦]?", w) and not w.startswith("⠠⠠") and not w.startswith("⠠⠄")
               for w in words(braille))


CONJUNCTIONS = {"or": "⠕⠗", "and": "⠯"}


def _conjunction_mismatch(print_text: str, braille: str) -> bool:
    """영문이 접속어(or, and) 한 단어뿐인데 점자가 그 단어의 전사가 아니면 True(M24)."""
    word = print_text.strip().lower()
    if word not in CONJUNCTIONS:
        return False
    expected = ("⠠" if print_text.strip()[0].isupper() else "") + CONJUNCTIONS[word]
    return "".join(braille.split()) != expected


def _untagged_before_math(el: Tag) -> bool:
    """<math> 바로 앞에 공백이 아닌 태그 없는 글이 있는지(M13·M26). 글 없는 태그(빈 span, <br>)는 건너뛴다."""
    for m in ([el] if el.name == "math" else el.find_all("math")):
        prev = m.previous_sibling
        while prev is not None:
            if isinstance(prev, NavigableString):
                if prev.strip():
                    return True
            elif prev.get_text().strip() or prev.name == "math":
                break  # 글이 든 태그(앞 수식 등)를 만나면 거기서 멈춘다
            prev = prev.previous_sibling
    return False


# 서체 기호(UEB 굵게 ⠘, 기울임 ⠨, 밑줄 ⠸ + 글자 ⠆/단어 ⠂/구절 ⠶). 영문 표시 <b> <i> <u>(U13)
# Nemeth 서체 기호: 굵게 ⠸⠰(글자)·⠸⠼(숫자), 기울임 ⠨⠰·⠨⠼(M36)
TYPEFORM = re.compile("[⠘⠨⠸][⠆⠂⠶]|[⠸⠨][⠰⠼]|⠠⠄[⠸⠨]")
NEMETH_TYPEFORM = re.compile("[⠸⠨][⠰⠼]")
# Nemeth 두 단어 이상 굵게 ⠠⠄⠸ … ⠸⠠⠄, 기울임 ⠠⠄⠨ … ⠨⠠⠄(Nemeth 2022 2장, 2026-12-09 Nemeth 10 `<b>like terms</b>`)
TYPEFORM_TAGS = {"strong": ("b", "⠘[⠆⠂⠶]|⠸[⠰⠼]|⠠⠄⠸"), "b": ("b", "⠘[⠆⠂⠶]|⠸[⠰⠼]|⠠⠄⠸"),
                 "em": ("i", "⠨[⠆⠂⠶⠰⠼]|⠠⠄⠨"), "i": ("i", "⠨[⠆⠂⠶⠰⠼]|⠠⠄⠨"), "u": ("u", "⠸[⠆⠂⠶]")}


def _lost_underline(el: Tag, braille: str) -> bool:
    """영문에 밑줄 <u>가 있는데 점자에 UEB 밑줄 기호가 없으면 True(M33). 밑줄을 영문에 나타낼 수 없다."""
    return bool(el.find("u")) and not re.search(TYPEFORM_TAGS["u"][1], braille)


# 스크립트 서체 기호(UEB 9.2: ⠈ + 글자 ⠆/단어 ⠂/구절 ⠶). 영문 태그 <b> <i> <u>로 나타낼 수 없다
SCRIPT_TYPEFORM = re.compile("⠈[⠆⠂⠶]")


def _lost_script(print_text: str, braille: str) -> bool:
    """점자에 스크립트 서체 기호가 있는데 영문에 나타낼 수 없으면 True. 쌍을 버린다(사용자 결정 2026-12-08,
    Foundation practice/13 Q6, Nemeth 서체 규칙 M36과 같은 원칙). 수식의 mathbb·mathcal 명령은 영문에 나타난 것으로 본다."""
    return bool(SCRIPT_TYPEFORM.search(braille)) and not re.search(r"\\math(?:bb|cal)", print_text)


def text_with_typeform(el: Tag, braille: str) -> str:
    """서체 태그를 <b>·<i>·<u>로 남긴 영문. 같은 행 점자에 그 서체 기호가 있는 종류만 남긴다(U13, Nemeth는 M36)."""
    el = copy.copy(el)
    for tag in el.find_all(list(TYPEFORM_TAGS)):
        short, cells = TYPEFORM_TAGS[tag.name]
        if re.search(cells, braille) and tag.get_text().strip():
            tag.insert_before(f"\x10{short}\x11")
            tag.insert_after(f"\x10/{short}\x11")
        tag.unwrap()
    try:
        s = text(el)
    except ValueError:
        return ""
    s = re.sub(r"\x10(/?[biu])\x11", r"<\1>", s)
    return re.sub(r"<(/?)([biu])>\s*<\1\2>", "", s)  # 이웃한 같은 태그를 잇는다(</b><b>)


def _only_math(div: Tag) -> bool:
    """<div> 안의 내용이 수식(<math>) 하나뿐인지."""
    maths = div.find_all("math", recursive=False)
    rest = "".join(s for s in div.find_all(string=True, recursive=False)).strip()
    return len(maths) == 1 and not rest and len(div.find_all(True, recursive=False)) == 1


def same_word_count(print_text: str, braille: str) -> bool:
    """전사 쌍은 영문과 점자의 단어 수가 같다. MathML에서 온 $TeX$는 공백 규칙이 달라 검사하지 않는다.

    Nemeth 코드 전환 기호(⠸⠩ 열기, ⠸⠱ 닫기)는 영문에 대응하는 글자가 없으므로 세지 않는다.
    """
    braille_words = [w for w in words(braille) if not _is_nemeth_switch(w)]
    if is_math_print(print_text):
        return True  # 수식은 영문과 점자의 띄어쓰기 규칙이 달라(9=5+4 ↔ ⠼⠊⠀⠐⠶⠀…) 단어 수를 비교하지 않는다
    # 숫자 공백(UEB 6.6): 한 수 안의 공백은 ⠐+숫자로 적어 점자 단어가 나뉘지 않는다(432 567 4000 ↔ ⠼⠙⠉⠃⠐⠑⠋⠛⠐⠙⠚⠚⠚)
    numeric_spaces = sum(len(NUMERIC_SPACE.findall(m.group(0))) for m in NUMBER_WITH_SPACES.finditer(braille))
    return len(words(print_text)) == len(braille_words) + numeric_spaces


# 수식 기호(write.LATEX_REV·MATH_CHARS의 기호, 첨자·분수 문자). 2026-12-09 사용자 결정: 숫자가 없는 수식(B ∪ D = ∅)이나
# 숫자 없는 + = (Na + O + H = NaOH), 비(Ratio 5:4), 도(sin 30°)도 수식이다. 띄어쓰기는 수식 규칙을 따르므로(UEB 11.2.2,
# Nemeth: 연산 기호는 붙이고 비교 기호는 띄운다) 영문 단어 수와 맞지 않는다
MATH_SIGNS = set("×÷·±≤≥≠≈∞π°∠△◯∪∩→←↔−∙∓≅≇⊥⟂∥∦∈∉⊂⊃⊆⊇∅∴∵□■▲⨀∡∝≡∀∃⟷▵⇀∼√¼½¾"
                 "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎")
_ASCII_MATH = re.compile(r"[A-Za-z0-9)] ?[=+<>] ?[A-Za-z0-9(]|\d:\d")


def is_math_print(print_text: str) -> bool:
    """영문에 수식이 있는지(단어 수 검사를 건너뛴다, 3장 "본문 쌍 규칙")."""
    if "$" in print_text or any(c in MATH_SIGNS for c in print_text):
        return True
    if re.search(r"\d", print_text) and re.search(r"[=+×÷<>≤≥≠∙·−]", print_text):
        return True  # 숫자와 연산 기호(9+____ = 87). 2026-12-09 이전 기준
    return bool(_ASCII_MATH.search(print_text))


_DIGIT = "⠁⠃⠉⠙⠑⠋⠛⠓⠊⠚"
NUMERIC_SPACE = re.compile(f"⠐[{_DIGIT}]")
NUMBER_WITH_SPACES = re.compile(f"⠼[{_DIGIT}⠂⠲]*(?:⠐[{_DIGIT}][{_DIGIT}⠂⠲]*)+")


def looks_like_variant(line: str, before: str) -> bool:
    """line이 바로 앞 문장과 단어 수가 같고 절반 이상 같은 단어인데 일부만 다른지(약자 설명 줄일 가능성)."""
    lw, bw = line.lower().split(), before.lower().split()
    if len(lw) != len(bw) or lw == bw or len(lw) < 2:
        return False
    same = sum(re.sub(r"\W", "", a) == re.sub(r"\W", "", b) for a, b in zip(lw, bw))
    return same * 2 >= len(lw)


def shortform_map(root: Tag) -> dict[str, str]:
    """페이지의 shortform 표(머리 행 `Word | Short Form | Braille`)가 보여 준 약자 표기 → 단어(사용자 요청 2026-12-09).
    예: Foundation 6b `its | xs | ⠭⠎`(UEB 10.9). 사이트가 직접 짝지어 보여 준 것만 쓴다."""
    out = {}
    for t in root.select("table.brailletable"):
        rows = [[text(td) for td in tr.find_all(["td", "th"])] for tr in t.find_all("tr")]
        head = [h.lower().replace(" ", "") for h in rows[0]] if rows else []
        k = head.count("word")
        if k == 0 or head.count("shortform") != k or len(head) % k:
            continue
        size = len(head) // k
        for row in rows[1:]:
            for g in range(k):
                cells, grp = row[g * size:(g + 1) * size], head[g * size:(g + 1) * size]
                if len(cells) < size:
                    continue
                word = re.sub(r"[^a-z]", "", cells[grp.index("word")].lower())
                short = re.sub(r"[^a-z]", "", cells[grp.index("shortform")].lower())
                if word and short:
                    out[short] = word
    return out


def is_abbreviation_of(short: str, full: str, known: dict[str, str] | None = None) -> bool:
    """short가 full의 약자 표기인지: 단어 수가 같고, 단어마다 글자가 순서대로 full 단어에 들어 있으며, 하나 이상 줄었다.
    known(페이지 shortform 표의 약자 → 단어)에 있는 짝도 약자로 본다(xs ↔ its, 글자 순서로는 확인할 수 없다)."""
    sw, fw = short.split(), full.split()
    if len(sw) != len(fw) or short == full:
        return False

    def letters(w):
        return re.sub(r"[^a-z]", "", w.lower())

    def subseq(a, b):
        it = iter(b)
        return all(ch in it for ch in a)

    # 약자는 단어마다 글자가 있고 첫 글자가 같다(fst/first, Gdman/Goodman). 9=5+4처럼 글자가 없는 줄은 약자가 아니다
    known = known or {}

    def matches(s, f):
        return bool(letters(s)) and (known.get(letters(s)) == letters(f) or
                                     (letters(s)[0] == letters(f)[:1] and subseq(letters(s), letters(f))))

    return all(matches(s, f) for s, f in zip(sw, fw)) and any(len(letters(s)) < len(letters(f)) for s, f in zip(sw, fw))


NEMETH_SWITCH = {"⠸⠩", "⠸⠱"}


def _is_nemeth_switch(w: str) -> bool:
    """전환 기호이거나, 닫기 기호 뒤에 문장부호 점자만 붙은 토큰(⠸⠱⠦, ⠸⠱⠲)(M30)."""
    return w in NEMETH_SWITCH or (w.startswith("⠸⠱") and all(c in "⠲⠦⠖⠂⠆⠒⠴⠄" for c in w[2:]))


def pages_text_safe(el: Tag) -> str:
    try:
        return text(el)
    except ValueError:
        return ""


def excluded_pairs(content: Tag) -> list[str]:
    """단어 수가 맞지 않아 제외한 본문 쌍과 표(analyze가 plan notes에 기록한다)."""
    out = []
    for p in content.find_all("p"):
        prev = p.find_previous_sibling()
        prev2 = prev.find_previous_sibling() if prev is not None else None
        if (_is_braille_p(p) and prev is not None and prev2 is not None and prev.name == prev2.name == "p"
                and not prev.select(".braille") and not prev2.select(".braille")):
            a, b = pages_text_safe(prev), pages_text_safe(prev2)
            if a and b and looks_like_variant(a, b) and not is_abbreviation_of(a, b, shortform_map(content)):
                out.append(f"약자 설명 줄로 보이나 확정 불가: {a[:40]!r} (앞 문장 {b[:40]!r})")
        try:
            mismatch = not same_word_count(text(prev), text(p)) if prev is not None and prev.name == "p" else False
        except ValueError as e:
            out.append(f"규칙 밖 수식: {e}")
            continue
        if (mismatch and _is_braille_p(p) and not p.find_parent("table") and prev is not None and prev.name == "p"
                and not prev.select(".braille") and text(prev)
                and not _is_braille_p(prev) and not _is_braille_p(p.find_next_sibling())):
            out.append(f"{text(prev)[:40]!r}↔{text(p)[:20]}")
    for p in content.find_all("p"):
        prev = p.find_previous_sibling()
        if not _is_braille_p(p) or prev is None or p.find_parent("table") or _is_braille_p(prev) \
                or _is_braille_p(p.find_next_sibling()):
            continue
        a, b = pages_text_safe(prev), text(p)
        if prev.name == "math" or (prev.name == "div" and _only_math(prev)):
            if a and _single_math_mismatch(a, b):
                out.append(f"단일 수식 쌍 제외(점자가 여러 단어): {a!r}↔{b[:30]}")
        elif prev.name == "p" and not prev.select(".braille") and a and _conjunction_mismatch(a, b):
            out.append(f"접속어 한 단어 문단 제외: {a!r}↔{b[:20]}")
    for t in content.select("table.brailletable"):
        try:
            cells = _table_cells(t)
        except ValueError as e:
            out.append(f"표(규칙 밖 수식): {e}")
            continue
        if cells and not _table_pairs(t):
            out.append(f"표(이름표로 판단): {', '.join(p for p, _ in cells[:4])}")
    return out


def _is_braille_cell(c: str) -> bool:
    return is_braille(c.replace(" ", ""))


def _table_pairs(table: Tag) -> list[tuple[str, str]]:
    """전사 표의 칸 쌍. 칸 하나라도 단어 수가 맞지 않으면 기호 이름표(예: Capital Letter | ⠠)로 보고 제외한다."""
    try:
        cells = _table_cells(table)
    except ValueError:
        return []  # 규칙 밖의 수식(세로셈 mtable 등)이 든 표는 쓰지 않는다
    return cells if all(same_word_count(p, b) for p, b in cells) else []


def _table_cells(table: Tag) -> list[tuple[str, str]]:
    """영문 행 바로 아래 점자 행이 칸마다 맞물린 표(세로 배치). 칸 하나가 한 쌍이다.

    '이름 | 점자'가 가로로 놓인 기호 설명표(예: Comma | ⠂)는 왼쪽이 영문 원문이 아니라 기호 이름이므로
    전사 쌍이 아니다. 세로 배치 행이 하나도 없는 표는 빈 목록을 돌려준다(수집 제외).
    """
    rows = [[text(td) for td in tr.find_all(["td", "th"])] for tr in table.find_all("tr")]
    header_pairs = _header_word_pairs(rows)
    if header_pairs is not None:
        return header_pairs
    dots_pairs = _dots_word_pairs(rows)
    if dots_pairs is not None:
        return dots_pairs
    roman_pairs = _roman_row_pairs(rows)
    if roman_pairs is not None:
        return roman_pairs
    pairs, vertical = [], False
    for upper, lower in zip(rows, rows[1:]):
        is_print_row = any(c and not _is_braille_cell(c) for c in upper)
        is_braille_row = any(lower) and all(not c or _is_braille_cell(c) for c in lower)
        if not (is_print_row and is_braille_row):
            continue
        vertical = True
        width = max(len(upper), len(lower))
        upper, lower = upper + [""] * (width - len(upper)), lower + [""] * (width - len(lower))  # 끝쪽 빈 칸
        for p, b in zip(upper, lower):
            if bool(p) != bool(b):
                raise ValueError(f"표에서 영문 칸과 점자 칸이 맞지 않음: {p!r} / {b!r}")
            if p:
                pairs.append((p, b))
    if not vertical:
        return _braille_above_pairs(rows)
    braille_cells = sum(1 for row in rows for c in row if c and _is_braille_cell(c))
    if braille_cells != len(pairs):
        raise ValueError(f"표의 점자 칸 {braille_cells}개 중 {len(pairs)}개만 영문 칸과 맞물림")
    return pairs


def _header_word_pairs(rows: list[list[str]]) -> list[tuple[str, str]] | None:
    """머리 행에 'Word'와 'Braille' 열이 있는 가로 배치 단어 표(사용자 결정 2026-12-09, Foundation 2 #0
    `Braille | Print | Word`, 5b `Word | Shortform | Braille | Word | …`). 같은 묶음의 Word 칸 ↔ Braille 칸이 한 쌍이다.
    표가 단어와 점자를 직접 짝지어 보여 주므로 쌍이 확인된다(0장). 'Print'·'Shortform' 열(글자 이름·약자 표기)은 영문이 아니라 쓰지 않는다.
    머리 행이 이 형태가 아니면 None(세로 배치 표로 본다)."""
    if not rows:
        return None
    head = [h.strip().lower() for h in rows[0]]
    k = head.count("word")
    if k == 0 or head.count("braille") != k or len(head) % k:
        return None
    size = len(head) // k
    groups = [head[g * size:(g + 1) * size] for g in range(k)]
    if any(g.count("word") != 1 or g.count("braille") != 1 for g in groups):
        return None
    pairs = []
    for row in rows[1:]:
        for g in range(k):
            cells = row[g * size:(g + 1) * size]
            if len(cells) < size:
                cells += [""] * (size - len(cells))
            word, braille = cells[groups[g].index("word")], cells[groups[g].index("braille")]
            if not word and not braille:
                continue
            if not word or not braille or not _is_braille_cell(braille) or _is_braille_cell(word):
                raise ValueError(f"단어 표에서 Word 칸과 Braille 칸이 맞지 않음: {word!r} / {braille!r}")
            if "⠐⠔" not in braille:
                word = re.sub(r"\s*\*+$", "", word)  # 각주 표시(5b `little *` ↔ ⠇⠇): 점자에 별표 ⠐⠔(UEB 3.3)가 없으면 학습용 표시
            pairs.append((word, braille))
    return pairs


def _braille_above_pairs(rows: list[list[str]]) -> list[tuple[str, str]]:
    """점자 행 하나 바로 아래 영문 행 하나가 칸마다 맞물린 2행 표(사용자 요청 2026-12-09, Nemeth 1a 숫자 표 `⠼⠂ | 1`,
    9a 로마 숫자 표 `⠰⠊ | i`). 영문 행이 위인 표가 하나도 아닐 때만 본다(영문·점자 행이 번갈아 있는 표와 섞지 않는다)."""
    if len(rows) != 2:
        return []
    upper, lower = rows
    if len(upper) != len(lower) or not all(c and _is_braille_cell(c) for c in upper) or             not all(c and not _is_braille_cell(c) for c in lower):
        return []
    return list(zip(lower, upper))


_ROMAN = re.compile(r"[ivxlcdm]+|[IVXLCDM]+")


def _roman_row_pairs(rows: list[list[str]]) -> list[tuple[str, str]] | None:
    """'iv | ⠊⠧' 처럼 행마다 로마 숫자 칸 하나와 점자 칸 하나인 표(사용자 요청 2026-12-09, Foundation 19b #0).
    같은 모양의 기호 이름표(Comma | ⠂)와 구분하려고 왼쪽 칸이 모두 로마 숫자일 때만 쓴다. 아니면 None."""
    if not rows or any(len(r) != 2 or not _ROMAN.fullmatch(r[0]) or not _is_braille_cell(r[1]) for r in rows):
        return None
    return [(r[0], r[1]) for r in rows]


_DOTS_NOTE = re.compile(r"\(dots? [1-6](?:-[1-6])*\) ?\(?[a-z]+\)?")


def _dots_word_pairs(rows: list[list[str]]) -> list[tuple[str, str]] | None:
    """'단어 | 점자 | (dots 4-5) u' 묶음이 빈 칸을 사이에 두고 놓인 단어 표(사용자 결정 2026-12-09, Foundation 9a·12a·12b
    초성 축약 단어 UEB 10.5). 표가 단어와 점자를 직접 짝지어 보여 준다. 셋째 칸은 점 번호 설명이라 쓰지 않는다.
    모든 행의 모든 묶음이 이 형태일 때만 쓰고, 아니면 None."""
    pairs = []
    for row in rows:
        groups, cur = [], []
        for c in row + [""]:
            if c:
                cur.append(c)
            elif cur:
                groups.append(cur)
                cur = []
        for g in groups:
            if len(g) != 3 or not re.fullmatch(r"[A-Za-z]+", g[0]) or not _is_braille_cell(g[1]) or not _DOTS_NOTE.fullmatch(g[2]):
                return None
            pairs.append((g[0], g[1]))
    return pairs or None


# ---- 기호 이름표(사용자 결정 2026-12-09): 이름을 문자 하나로 적을 수 있는 기호만 수집한다 ----
# 사이트가 이름 칸에 문자를 함께 보여 주면(Period (.), Angle ∠) 그 문자를, 이름만 있으면 아래 고정표로 정해지는 것만 쓴다.
# 문자로 적을 수 없는 이름(Capital Letter, 각종 indicator·terminator, 도형 이름)과 문자가 여럿으로 갈리는 이름
# (Dash: – —, Ellipsis: … ..., Bullet, Ditto)은 쓰지 않는다. 사이트에 없는 점자는 만들지 않는다(점자는 표의 칸 그대로).
SYMBOL_NAMES = {"comma": ",", "period": ".", "question mark": "?", "exclamation point": "!", "exclamation mark": "!",
                "semicolon": ";", "colon": ":", "apostrophe": "'", "hyphen": "-", "ampersand": "&", "asterisk": "*",
                "hashtag": "#", "percent": "%", "forward slash": "/", "cent": "¢"}
_NAME_WORD = r"\(?[A-Za-z]+(?:[-'’/][A-Za-z]+)*\)?,?"
_NAME = rf"{_NAME_WORD}(?:\s+{_NAME_WORD})*"
_SYM = r"(?:\$\\[A-Za-z]+\$|[^\sA-Za-z0-9()$\\]{1,2})"  # 통화 $(내부 표지 \$)는 수식 구분자 $와 헷갈려 쓰지 않는다
OPERATION_NAMES = {"minus": "−", "multiplication": "×"}
PUNCT_NAMES = [
    (r"opening (?:double )?quotation marks?\s*(?:\(\s*\"\s*\))?", "“"),   # UEB 7.6 ⠦
    (r"closing (?:double )?quotation marks?\s*(?:\(\s*\"\s*\))?", "”"),   # UEB 7.6 ⠴
    (r"opening single quotation marks?\s*(?:\(\s*'\s*\))?", "‘"),         # UEB 7.6 ⠠⠦
    (r"closing single quotation marks?\s*(?:\(\s*'\s*\))?", "’"),         # UEB 7.6 ⠠⠴
    (r"ellipsis\s*\(\s*3 periods\s*\)", "..."),                           # UEB 7.3 ⠲⠲⠲
]
_NOT_SYMBOL_NAME = re.compile(r"indicator|terminator|prefix|capital", re.I)


def _is_greek(ch: str) -> bool:
    return len(ch) == 1 and "Ͱ" <= ch <= "Ͽ"


# ---- 2026-12-09 사용자 결정(⑤ A안): 기호 이름표에서 빠졌던 칸 ----
# ⑤-1 함수 이름 칸 `sine, sin`: 사이트가 칸에 적은 약어(UEB 11 기술 지침·Nemeth 함수 이름은 약어 그대로 적는다)
FUNCTION_ABBRS = {"sin", "cos", "tan", "log", "ln", "sec", "csc", "cot"}
# ⑤-2 그리스 문자 이름(Nemeth 9b). 점자가 소문자(⠨⠁, 대문자는 ⠠⠨⠁)이므로 소문자 문자로 적는다
GREEK_NAMES = dict(zip(
    "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau upsilon phi chi psi omega".split(),
    "αβγδεζηθικλμνξοπρστυφχψω"))
# ⑤-4 도형 이름: 표준 문자와 표준 LaTeX 명령이 모두 있는 것만. 점자가 도형 기호 ⠫로 시작하는 완전한 기호일 때만 쓴다
SHAPE_NAMES = {"square": "□", "circle": "◯", "triangle": "△", "angle": "∠"}
# ⑤-3 사이트가 이름과 함께 문자를 보여 준 칸 중 기존 형태(`Period (.)`)에 맞지 않는 것
SHOWN_SYMBOL = [
    re.compile(r".*\bEmpty Set\s+(∅|\{ \})"),                     # Null - Empty Set ∅, No elements - Empty Set { }
    re.compile(r"(?:@ symbol|\"?At sign\"?\s*(@))"),               # @ symbol, "At sign" @
    re.compile(r"[A-Za-z' ]+\s+([\U0001D400-\U0001D7FF])"),       # Euler's Number 𝑒, Imaginary Number 𝒾(수학 글자 그대로)
    re.compile(r"[A-Za-z]+\s+([!])\s+\([a-z ]+\)"),               # Factorial ! (product of integers)
    re.compile(r"[A-Za-z]+\s+\([a-z ]+\)\s*\$([*])\$"),          # Asterisk (star product) $*$
    re.compile(r"Absolute Value\s+(\|[a-z]\|)"),                  # Absolute Value |x|
    re.compile(r"(?:[A-Za-z]+\s+\()?backslash\)?\s*(\\)?", re.I),  # Drop (backslash) \, Backslash
    re.compile(r"Division; Divide-by \((÷)\)"),                   # Division; Divide-by (÷)
]


def _shown_symbol(c: str) -> str | None:
    for pat in SHOWN_SYMBOL:
        m = pat.fullmatch(c)
        if m:
            got = next((g for g in m.groups() if g), None)
            if got is None:
                got = "@" if "@" in c else "\\" if "backslash" in c.lower() else None
            return got
    return None


def _symbol_of(cell: str, braille: str = "") -> str | None:
    """기호 이름표의 이름 칸 → 영문 문자. 정할 수 없으면 None."""
    c = cell.strip()
    fn = re.fullmatch(r"[A-Za-z]+,\s*([a-z]{2,3})", c)
    if fn and fn.group(1) in FUNCTION_ABBRS:
        return fn.group(1)
    if c.lower() in GREEK_NAMES and braille.startswith("⠨"):
        return GREEK_NAMES[c.lower()]
    if c.lower() in SHAPE_NAMES and braille.startswith("⠫"):
        return SHAPE_NAMES[c.lower()]
    shown = _shown_symbol(c)
    if shown:
        return shown
    if _is_greek(c):
        return c  # 그리스 문자 칸은 그 자체가 영문(인쇄) 글자다(UEB_Advanced 6 α ↔ ⠨⠁)
    if _NOT_SYMBOL_NAME.search(c):
        return None
    for pat, ch in PUNCT_NAMES:
        if re.fullmatch(pat, c, re.I):
            # 방향이 있는 따옴표·줄임표(UEB 7.6, 7.3, 사용자 결정 2026-12-09). 사이트가 괄호에 보인 " ' 는 여닫음을
            # 구분하지 못하므로 이름이 가리키는 문자로 적는다. 줄임표는 사이트가 "3 periods"라고 밝힌 것만
            return ch
    op = re.fullmatch(r"(minus|multiplication)\s*(?:\(\s*[-x]\s*\))?", c, re.I)
    if op:
        # 연산 기호 이름(UEB 3.17: ⠐⠤ minus sign −, ⠐⠦ multiplication sign ×). 사이트가 괄호에 적은 ASCII 대용 글자
        # (- 는 붙임표, x 는 글자)로 쓰면 뜻이 달라지므로 이름이 가리키는 기호 문자로 적는다(사용자 결정 2026-12-09)
        return OPERATION_NAMES[op.group(1).lower()]
    m = (re.fullmatch(rf"({_NAME})\s*\(({_SYM})\)", c)       # Period (.)
         or re.fullmatch(rf"({_NAME})\s*({_SYM})", c))       # Angle ∠, Right pointing arrow $\rightarrow$
    if m:
        sym = m.group(2)
        if sym.isascii() and c[len(m.group(1))] not in " (":
            return None  # 이름에 붙은 ASCII 기호는 약어 점·각주 표시다(Termination Ind., ll*)
        letters = [ch for ch in sym if ch.isalpha()]
        return sym if not letters or all(_is_greek(ch) for ch in letters) or sym.startswith("$\\") else None
    return SYMBOL_NAMES.get(c.lower())


def symbol_name_pairs(table: Tag) -> list[tuple[str, str]]:
    """'이름 | 점자'가 가로로 놓인 기호 이름표에서 문자로 적을 수 있는 기호의 (문자, 점자) 쌍.
    한 표 안에서 같은 문자가 다른 점자로 나오면(Opening/Closing Quotation Marks (")) 어느 쪽인지 문자로 나타낼 수 없어 모두 뺀다."""
    try:
        rows = [[text(td) for td in tr.find_all(["td", "th"])] for tr in table.find_all("tr")]
    except ValueError:
        return []
    pairs = []
    head = [h.lower() for h in rows[0]] if rows else []
    if len(head) == 3 and "open" in head[1] and "close" in head[2]:
        # 여닫는 괄호 표 `이름 문자 문자 | 여는 점자 | 닫는 점자`(Foundation 10b `Parentheses ( ) | ⠐⠣ | ⠐⠜`, UEB 7.1).
        # 이름 칸에 사이트가 보여 준 두 문자를 차례로 여는·닫는 점자와 짝짓는다(사용자 요청 2026-12-09)
        for row in rows[1:]:
            m = re.fullmatch(rf"{_NAME}\s+(\S)\s+(\S)", row[0].strip()) if len(row) == 3 else None
            if m and not m.group(1).isalnum() and not m.group(2).isalnum() and all(_is_braille_cell(b) for b in row[1:]):
                # 꺾쇠괄호는 사이트 표의 ‹ ›(U+2039/203A) 대신 < >로 적는다(사용자 결정 2026-12-09, UEB 7.1 목록·같은 페이지 본문 `<frown>`)
                o, c = (ANGLE_BRACKETS.get(x, x) for x in m.groups())
                pairs += [(o, row[1].strip("⠀ ")), (c, row[2].strip("⠀ "))]
        return pairs
    for row in rows:
        for a, b in zip(row, row[1:]):
            if a and b and not _is_braille_cell(a) and _is_braille_cell(b):
                sym = _symbol_of(a, b)
                if sym:
                    pairs.append((sym, b.strip("⠀ ")))
    if _header_word_pairs(rows) is not None:
        return []  # Word|Braille 머리 행이 있는 단어 표는 기호 이름표가 아니다(Foundation 5b `little *`의 *는 각주 표시)
    try:
        vertical = _table_cells(table)  # 이름 행 바로 아래 점자 행(Foundation 3b #0 `Period` 위, `⠲` 아래)
    except ValueError:
        vertical = []
    for a, b in vertical:
        sym = _symbol_of(a, b)
        if sym:
            pairs.append((sym, b.strip("⠀ ")))
    seen = {}
    for p, b in pairs:
        seen.setdefault(p, set()).add(b)
    return [(p, b) for p, b in pairs if len(seen[p]) == 1]


SYMBOL_PARAGRAPH = re.compile(r"(.+?):\s*([⠀-⣿]+)")


def symbol_name_paragraph(p: Tag) -> tuple[str, str] | None:
    """'이름: 점자'가 한 문단에 있는 기호 설명(Foundation 3b `Period: ⠲`). 이름을 문자 하나로 적을 수 있을 때만 쌍이다
    (사용자 결정 2026-12-09, 위 SYMBOL_NAMES 규칙과 같다)."""
    try:
        m = SYMBOL_PARAGRAPH.fullmatch(text(p))
    except ValueError:
        return None
    if not m:
        return None
    sym = _symbol_of(m.group(1))
    return (sym, m.group(2).strip("⠀")) if sym else None


# 설명 표의 칸 이름(Foundation 3b Example): 앞에 붙는 지시자 칸과 뒤에 붙는 문장부호 칸
SYMBOL_HEADING = re.compile(r"(.+?)\s+([⠀-⣿]+)")


def _heading_pairs(content: Tag) -> dict[int, tuple[str, str]]:
    """'이름 문자 점자' 소제목(Foundation 11a `Dash – ⠠⠤`, UEB 3.1~3.3·7.2, 사용자 요청 2026-12-09)의 (문자, 점자).
    같은 페이지 표에서 이미 모은 쌍(¢ & @ *)은 다시 넣지 않는다. 이름만 있는 `Bullet ⠸⠲`은 같은 페이지 예시가
    `• first` ↔ `⠸⠲⠀⠋⠌`처럼 그 점자를 • 로 보여 줄 때만 • 로 적는다."""
    table_pairs = {pr for t in content.select("table.brailletable") for pr in _extra_table_rows(t)}
    para = list(_paragraph_pairs(content).values())
    out = {}
    for h in content.find_all(["h2", "h3", "h4"]):
        m = SYMBOL_HEADING.fullmatch(pages_text_safe(h))
        if not m:
            continue
        name, braille = m.group(1).strip(), m.group(2)
        sym = _symbol_of(name, braille)
        if sym is None and name.lower() == "bullet" and any(
                pt.startswith("• ") and bt.startswith(braille + "⠀") for pt, bt in para):
            sym = "•"
        if sym and (sym, braille) not in table_pairs:
            out[id(h)] = (sym, braille)
    return out


ANNOTATION_PREFIX = {"cap.", "cap. word"}                 # 대문자 기호는 다음 글자 앞에 띄지 않고 붙는다(UEB Section 8)
ANNOTATION_SUFFIX = {"excl. pt.", "?", ".", "!", ","}     # 문장부호는 앞 단어에 붙는다(UEB Section 7)


def annotated_sentence_pairs(table: Tag) -> list[tuple[str, str]]:
    """칸 이름이 붙은 문장 설명 표(사용자 결정 2026-12-09, Foundation 3b Example):
    표 바로 앞 영문 문단 N개(`HEY! Can you wait?`, `My feet hurt.`)와 표의 (설명 행, 점자 행) N쌍을 차례로 짝짓는다.
    점자는 사이트 칸을 표가 적은 이름대로 잇기만 한다(지시자 칸은 다음 칸 앞, 문장부호 칸은 앞 칸 뒤, 단어 사이 ⠀).
    표의 단어 칸이 영문 문단의 단어와 순서대로 모두 같을 때만 쓴다. 하나라도 어긋나면 표 전체를 쓰지 않는다."""
    try:
        rows = [[text(td) for td in tr.find_all(["td", "th"])] for tr in table.find_all("tr")]
    except ValueError:
        return []
    rows = [r for r in rows if any(r)]
    if not rows or len(rows) % 2:
        return []
    built = []
    for up, low in zip(rows[::2], rows[1::2]):
        if not any(c.lower() in ANNOTATION_PREFIX | ANNOTATION_SUFFIX for c in up):
            return []
        low = low + [""] * (len(up) - len(low))
        words, braille, pending = [], "", ""
        for p, b in zip(up, low):
            if not p and not b:
                continue
            if not p or not b or not _is_braille_cell(b) or _is_braille_cell(p):
                return []
            label = p.lower()
            if label in ANNOTATION_PREFIX:
                pending += b
            elif label in ANNOTATION_SUFFIX:
                if not braille or pending:
                    return []
                braille += b
            else:
                braille += ("⠀" if braille else "") + pending + b
                pending = ""
                words.append(label)
        if pending or not words:
            return []
        built.append((words, braille))
    prints = []
    prev = table.find_previous_sibling()
    while prev is not None and prev.name in ("p", "br") and len(prints) < len(built):
        if prev.name == "p":
            t = text(prev)
            if not t or any(is_braille(ch) for ch in t):
                break
            prints.insert(0, t)
        prev = prev.find_previous_sibling()
    if len(prints) != len(built):
        return []
    out = []
    for print_text, (words, braille) in zip(prints, built):
        if [w.lower() for w in re.findall(r"[A-Za-z']+", print_text)] != words:
            return []
        out.append((print_text, braille))
    return out


def _extra_table_rows(table: Tag) -> list[tuple[str, str]]:
    """전사 표(_table_pairs)가 아닌 표에서 쓰는 쌍: 칸 이름 문장 설명 표, 아니면 기호 이름표(사용자 결정 2026-12-09)."""
    return annotated_sentence_pairs(table) or symbol_name_pairs(table)


def is_sentence_table(table: Tag) -> bool:
    """영문 마지막 칸이 문장부호(. ? ! …)인 표는 한 문장을 단어별로 나눈 예시 표다(This child still wants to go out .)."""
    cells = _table_pairs(table)
    return bool(cells) and cells[-1][0].strip() in {".", "?", "!", "…"} or (
        bool(cells) and bool(re.search(r"[.?!…]$", cells[-1][0])) and len(cells) >= 3)


def table_candidates(content: Tag) -> list[dict]:
    """전사 표 목록: analyst가 문장 표인지 판단하도록 번호와 합친 영문을 보여 준다."""
    out = []
    for i, t in enumerate(content.select("table.brailletable")):
        cells = _table_pairs(t)
        if cells:
            out.append({"index": i, "text": " ".join(p for p, _ in cells)[:200], "cells": len(cells),
                        "auto_sentence": is_sentence_table(t)})
    return out


def extract_lesson(content: Tag, word_tables=False, sentence_tables: tuple = ()) -> list[tuple[str, str]]:
    """본문: 짝이 있는 점자 문단과 표를 문서 순서대로 모은다.

    표 정책(사용자 결정 2026-12-04): 한 문장을 단어별 칸으로 나눈 예시 표(sentence_tables로 지정되거나 끝 칸이 문장부호)는
    한 문장으로 합쳐 1행으로 쓴다. 축약어 자체를 나열한 표는 쓰지 않고, 축약이 든 실제 단어 예시 표(word_tables로 지정)와 Foundation Unit 1 표만 칸마다 쓴다.
    """
    para = _paragraph_pairs(content)
    rows = []
    tables = content.select("table.brailletable")
    heads = _heading_pairs(content)
    for el in content.find_all(["p", "table", "h2", "h3", "h4"]):
        if id(el) in heads:
            rows.append(heads[id(el)])  # 기호 소제목(사용자 요청 2026-12-09)
            continue
        if el.name == "table" and "brailletable" in el.get("class", []):
            cells = _table_pairs(el)
            if not cells:
                rows += _extra_table_rows(el)  # 칸 이름 문장 설명 표·기호 이름표(사용자 결정 2026-12-09)
                continue
            i = tables.index(el)
            if i in sentence_tables or is_sentence_table(el):
                rows.append(join_sentence_cells(cells))
            elif _is_word_table(word_tables, i):
                rows += cells
        elif id(el) in para:
            rows.append(para[id(el)])
        elif el.name == "p" and (sym := symbol_name_paragraph(el)):
            rows.append(sym)  # 'Period: ⠲' 문단(사용자 결정 2026-12-09)
    return rows


BRAILLE_SPACE = "\u2800"


def join_sentence_cells(cells: list[tuple[str, str]]) -> tuple[str, str]:
    """단어 칸들을 한 문장으로 잇는다. 영문 칸이 문장부호뿐이면 영문·점자 모두 앞 칸에 공백 없이 붙인다.

    예: ("go","⠛") ("out","⠳") (".","⠲") → ("go out.", "⠛⠀⠳⠲")
    """
    p_out, b_out = "", ""
    for p, b in cells:
        # 칸 앞뒤의 점자 공백은 배치용이라 잇는 공백과 겹쳐 ⠀⠀가 된다(Foundation 9a #3 `⠀⠃⠗⠐⠳`). 칸 사이는 공백 하나다
        b = b.strip(BRAILLE_SPACE)
        attach = bool(re.fullmatch(r"[.,?!:;…]+", p.strip())) and p_out
        p_out += ("" if attach or not p_out else " ") + p
        b_out += ("" if attach or not b_out else BRAILLE_SPACE) + b
    return p_out, b_out


def _answer_after(label: Tag) -> Tag | None:
    """label 바로 뒤, 다음 문제가 시작되기 전에 나오는 'The correct answer is:' 문단."""
    for el in label.next_elements:
        if not isinstance(el, Tag):
            continue
        if el.name == "label" and "braille" in el.get("class", []):
            return None
        if el.name == "p" and text(el).startswith("The correct answer is:"):
            return el
    return None


def extract_practice(question: Tag, answers: Tag) -> list[tuple[str, str]]:
    rows = []
    for label in _translate_labels(answers):
        ans = _answer_after(label)
        if ans is None:
            raise ValueError(f"{label.get('for')}: 정답 문단을 찾지 못함")
        rows.append((text(ans).split(":", 1)[1].strip(), text(label)))
    if [text(l) for l in _translate_labels(question)] != [b for _, b in rows]:
        raise ValueError("문제 페이지와 채점 페이지의 점자가 다름")
    return rows


# ---- 객관식(U10)·Yes/No(U12): 영문 문항과 점자의 짝을 사이트 채점으로 확인한다 ----

def choice_questions(content: Tag) -> list[dict]:
    """영문↔점자 짝을 묻는 객관식 문항. 다른 형태(점자만, 짝짓기, 영문 보기)는 넣지 않는다.

    yesno: "Is this sentence brailled correctly for:" + 영문 문단 + legend.braille + 보기 Yes/No
    print_choice: 점자→영문을 묻는 문구("What does this phrase say?", "Choose the correct print transcription for:" 등)
                  + legend(점자) + 영문 보기들(사용자 결정 2026-12-09)
    braille_choice: 영문→점자를 묻는 문구("How would you braille …", "brailled correctly for:", "Choose the braille sentence/phrase
                    that matches …", "Choose the correct braille transcription for:" 등) + legend(영문) + 점자 보기들
    """
    out = []
    for fs in content.select("fieldset"):
        try:
            q = _choice_question(fs) or _print_choice_question(fs)
        except ValueError:
            continue  # 규칙 밖의 수식이 든 문항은 쓰지 않는다(그 문항만 건너뛴다)
        if q:
            out.append(q)
    return out


BRAILLE_TO_PRINT = re.compile(r"print transcription|print \w+ that matches this braille")


def _choice_question(fs: Tag) -> dict | None:
    radios = fs.select('input[type="radio"]')
    if radios:
        name = radios[0].get("name", "")
        labels = [fs.select_one(f'label[for="{r.get("id")}"]') for r in radios]
        if any(lb is None for lb in labels):
            return None
        choices = [text(lb) for lb in labels]
        legend = fs.find("legend")
        box = fs.find_parent("div") or fs
        # 빈 <p>는 건너뛴다: v4 캐시는 브라우저가 정리한 DOM이라 사이트의 중첩 <p>(… for: <p>영문</p></p>)가
        # "<p>… for: </p><p>영문</p><p></p>"로 풀려 저장된다(2026-12-08 Foundation practice/10b)
        def prev_p(tag):
            q = tag.find_previous_sibling("p") if tag is not None else None
            while q is not None and not text(q):
                q = q.find_previous_sibling("p")
            return q
        prompt = prev_p(box)
        prompt2 = prev_p(prompt)
        ask = " ".join(text(p) for p in (prompt2, prompt) if p is not None).lower()
        # 영문→점자를 묻는 문구면 모두 대상(3장 "객관식", 사용자 결정 2026-12-08): 문구에 braille(또는 transcribed correctly)가 있고 점자→영문 방향
        # ("print transcription", "print … that matches this braille")이 아니다. 구조 검사(영문 legend + 점자 보기)는 아래에서 한다.
        # "transcribed correctly"(문구에 braille 없음)도 대상(사용자 결정 2026-12-08, Foundation practice/4 Q12). 방향은 구조로 본다.
        if not ("braille" in ask or "transcribed correctly" in ask) or BRAILLE_TO_PRINT.search(ask):
            return None
        if choices == ["Yes", "No"] and "brailled correctly" not in ask and "transcribed correctly" not in ask:
            return None
        if choices == ["Yes", "No"] and legend is not None and "braille" in legend.get("class", []) and prompt is not None:
            return {"name": name, "kind": "yesno", "print": _yesno_print(text(prompt)), "print_el": prompt,
                    "braille": text(legend), "choices": choices}
        if (legend is not None and "braille" not in legend.get("class", []) and text(legend)
                and all("braille" in lb.get("class", []) for lb in labels)):
            return {"name": name, "kind": "braille_choice", "print": text(legend), "print_el": legend, "choices": choices}
    return None


# 점자→영문 객관식 문구(사용자 결정 2026-12-09): 점자 legend를 보고 영문 보기를 고른다. 문법 지식을 묻는 문항
# ("Where does the grade 1 indicator go…", "Why are there grade 1 indicators…")은 정답 보기가 점자의 영문이 아니므로 대상이 아니다.
PRINT_CHOICE_ASK = re.compile(r"what does (?:the following |this )(?:braille )?(?:phrase|sentence|word|math problem) say"
                              r"|identify the following word|print transcription for"
                              r"|print \w+ that matches this braille")  # Foundation practice/18 Q10


def _print_choice_question(fs: Tag) -> dict | None:
    """점자 legend + 영문 보기(사용자 결정 2026-12-09). 정답 보기의 영문 ↔ legend 점자가 쌍이다."""
    radios = fs.select('input[type="radio"]')
    if not radios:
        return None
    labels = [fs.select_one(f'label[for="{r.get("id")}"]') for r in radios]
    legend = fs.find("legend")
    if any(lb is None for lb in labels) or legend is None:
        return None
    braille = text(legend)
    choices = [text(lb) for lb in labels]
    if not braille or not is_braille(braille.replace(" ", "")) or choices == ["Yes", "No"]:
        return None
    if any(not c or is_braille(c.replace(" ", "")) for c in choices):
        return None
    box = fs.find_parent("div") or fs
    prompt = box.find_previous_sibling("p")
    while prompt is not None and not text(prompt):
        prompt = prompt.find_previous_sibling("p")
    if prompt is None or not PRINT_CHOICE_ASK.search(text(prompt).lower()):
        return None
    return {"name": radios[0].get("name", ""), "kind": "print_choice", "braille": braille, "choices": choices,
            "labels": labels}


def _yesno_print(eng: str) -> str:
    """문구와 영문이 한 <p>에 있으면("Is this sentence brailled correctly for: Typical sight is 20/20.") 영문은 "for:" 뒤다
    (Foundation practice/10a Q2). 문구가 따로 있는 <p>(… for: </p><p>영문</p>)는 그대로 영문이다."""
    m = re.match(r"Is this .*?(?:brailled|transcribed) correctly for:\s*(\S.*)$", eng)
    if m:
        return m.group(1)
    # 콜론 없이 문구 안에 영문이 든 경우("Is this number brailled correctly for 1,345?", Foundation practice/8 Q9):
    # 끝의 ?는 문구의 물음표이므로 뗀다(사용자 결정 2026-12-08)
    m = re.match(r"Is this .*?(?:brailled|transcribed) correctly for\s+(\S.*?)\?$", eng)
    if m:
        return m.group(1)
    # 물음표로 끝난 문구 뒤에 영문(수식)이 같은 <p>에 이어지는 경우("Is this math expression transcribed correctly? <br><math>…",
    # UEB_Advanced practice/4a Q5): 문구 뒤가 영문이다(위 Foundation practice/8 결정과 같은 경우, 2026-12-08)
    m = re.match(r"Is this .*?(?:brailled|transcribed) correctly\?\s*(\S.*)$", eng)
    return m.group(1) if m else eng


def _choice_print(q: dict, braille: str) -> str | None:
    """객관식 영문에 lesson 문단과 같은 서체 규칙을 적용한다(1장 "서체는 태그로 표시한다", UEB Section 9, Foundation practice/13).
    밑줄이나 Nemeth 서체를 영문 태그로 다 나타낼 수 없으면 None(쌍을 버린다, M33·M36)."""
    el, plain = q.get("print_el"), q["print"]
    if el is None:
        return plain
    if _lost_underline(el, braille) or _lost_script(plain, braille):
        return None
    if not TYPEFORM.search(braille):
        return plain
    tagged = text_with_typeform(el, braille)
    if not tagged:
        return plain
    if q["kind"] == "yesno":
        tagged = _yesno_print(tagged)
    nemeth_marks = len(NEMETH_TYPEFORM.findall(braille)) - tagged.count("#")
    if nemeth_marks > 0 and nemeth_marks != len(re.findall(r"<[bi]>", tagged)):
        return None
    return tagged


def choice_results(graded: Tag) -> dict[str, tuple[int | None, str]]:
    """채점 페이지의 문항별 (체크된 보기 번호, Correct/Incorrect)."""
    out = {}
    for fs in graded.select("fieldset"):
        radios = fs.select('input[type="radio"]')
        if not radios:
            continue
        checked = [i for i, r in enumerate(radios) if r.has_attr("checked")]
        box = fs.find_parent("div") or fs
        res = box.find_next_sibling("p")
        out[radios[0].get("name", "")] = (checked[0] if len(checked) == 1 else None, text(res) if res is not None else "")
    return out


def max_choices(content: Tag) -> int:
    """영문↔점자 객관식(choice_questions) 중 가장 많은 보기 수. 수집하지 않는 객관식(점자→영문 보기 등)의 보기 수는
    세지 않는다(보기별 화면은 정답 확인에 필요한 만큼만 받는다, CLAUDE.md 4장 "캐시 규칙")."""
    return max((len(q["choices"]) for q in choice_questions(content)), default=0)


def extract_choices(content: Tag, graded: dict[int, Tag]) -> list[tuple[str, str, str]]:
    """(문항 이름, 영문, 점자). graded[k]는 모든 문항에 보기 k(없으면 마지막 보기)를 골라 제출한 채점 페이지다.
    골든 조건: 보기마다 그 보기가 실제로 체크되어 채점됐고, 정확히 한 보기만 Correct이고, 영문·점자 단어 수가 맞는다.
    Yes/No는 정답이 Yes일 때만 쓴다."""
    results = {k: choice_results(g) for k, g in graded.items()}
    rows = []
    for q in choice_questions(content):
        m = len(q["choices"])
        if any(k not in results for k in range(m)):
            continue
        marks = [results[k].get(q["name"], (None, "")) for k in range(m)]
        if any(checked != k for k, (checked, _) in enumerate(marks)):
            continue  # 고른 보기가 채점에 반영되지 않았다
        correct = [k for k, (_, res) in enumerate(marks) if res == "Correct"]
        if len(correct) != 1:
            continue
        if q["kind"] == "yesno":
            if q["choices"][correct[0]] != "Yes":
                continue  # 일부러 틀린 점자(정답 No)는 쌍이 아니다
            braille = q["braille"]
        elif q["kind"] == "print_choice":
            # 정답 보기의 영문이 다른 보기와 글자로 같으면(분수선 모양·취소선처럼 영문 글자로 나타나지 않는 차이,
            # Nemeth 6 `\frac{4}{5}` 두 개, Foundation 4 tally) 영문이 점자를 다 나타내지 못하므로 버린다
            ans = q["choices"][correct[0]]
            if q["choices"].count(ans) != 1 or q["labels"][correct[0]].find("del") is not None:
                continue
            braille = q["braille"]
            q = {**q, "print": ans, "print_el": q["labels"][correct[0]]}
        else:
            braille = q["choices"][correct[0]]
        print_text = _choice_print(q, braille)
        if print_text is None:
            continue
        pair = (print_text, braille)
        if same_word_count(q["print"], braille):
            rows.append((q["name"], *pair))
    return rows


def extract_practice_all(question: Tag, graded: dict[int, Tag]) -> list[tuple[str, str]]:
    """옮겨 쓰기 문제(채점 정답 공개)와 객관식·Yes/No 문제(채점으로 확인)를 문항 순서대로 모은다.
    graded[마지막 보기 번호]는 submit_practice의 결과다(같은 이름 라디오 값이 덮여 마지막 보기를 고른 제출)."""
    last = graded[max(graded)]
    num = lambda name: int(re.search(r"\d+", name).group())  # noqa: E731
    rows = [(num(lb.get("for")), p, b) for lb, (p, b) in zip(_translate_labels(question), extract_practice(question, last))]
    rows += [(num(n), p, b) for n, p, b in extract_choices(question, graded)]
    return [(p, b) for _, p, b in sorted(rows, key=lambda r: r[0])]


def extract_passage(content: Tag) -> list[tuple[str, str]]:
    """reading과 assessment(지문 평가의 지문 부분). 객관식 문항은 영문 정답이 없어 추출하지 않는다."""
    # 쌍의 근거는 단어 수 맞춤(_passage_pairs)이다. 페이지의 "Word Count"는 읽기 속도용 수치라
    # 제목·하이픈 단어를 세는 방식이 페이지마다 달라 판정에 쓰지 않는다.
    pairs = _passage_pairs(content)
    if pairs is None:
        raise ValueError("Answers 문단과 점자를 단어 수로 맞출 수 없음")
    return pairs


extract_reading = extract_passage


def extract_dictation(question: Tag, answers: Tag) -> list[tuple[str, str]]:
    prints = _text_version(question)
    if prints is None:
        raise ValueError("Text Version of Audio를 찾지 못함")
    brailles = []
    for p in answers.find_all("p"):
        if text(p).startswith("The correct answer is:"):
            div = p.find_next_sibling("div", class_="braille")
            if div is None:
                raise ValueError("점자 정답(div.braille)을 찾지 못함")
            brailles.append(text(div))
    if len(prints) != len(brailles):
        raise ValueError(f"영문 {len(prints)}개 / 점자 정답 {len(brailles)}개")
    rows = []
    for i, (p, b) in enumerate(zip(prints, brailles), 1):
        m = re.fullmatch(rf"{i}\.\s*(.+)", p.strip())  # 문항 번호("1. ")는 점자 정답에 없으므로 떼어 낸다
        if m is None:
            raise ValueError(f"Text Version {i}번째 줄의 번호가 맞지 않음: {p!r}")
        rows.append((m.group(1), b))
    return rows
