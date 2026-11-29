"""Build the standalone HTML editor with ReportLab, svglib and FontTools."""

from base64 import b64encode
from html import escape
from io import BytesIO
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

import build_zhvachka_dialogues as handout
from zhiza_lesson_illustrations import object_svg

TEMPLATE = Path(__file__).with_name("zhvachka-editor.html")
OUTPUT = handout.ROOT / "output/html/zhvachka-editor.html"
PICTURE_PROMPT = "Exercise. Recall names of these words:"
TITLES = ("жва́чка", "Упражне́ние", "Диало́ги")


def data_uri(data, kind):
    return f"data:{kind};base64,{b64encode(data).decode('ascii')}"


def embedded_font(file, characters=None):
    font = TTFont(handout.FONTS / file)
    font.recalcTimestamp = False
    if characters:
        sub = subset.Subsetter()
        sub.populate(text=characters)
        sub.subset(font)
    font.flavor = "woff"
    out = BytesIO()
    font.save(out)
    return data_uri(out.getvalue(), "font/woff")


def font_styles():
    definitions = (
        ("Golos", 400, "GolosText-Print-Regular-Stress.ttf", None),
        ("Golos", 700, "GolosText-Print-Bold-Stress.ttf", None),
        ("Dela", 400, "DelaGothicOne-Regular.ttf", "жиза" + "".join(TITLES)),
        ("Literata", 400, "Literata-Print-Regular.ttf",
         "".join(handout.CHORUS_XITSONGA) + "".join(map("".join, handout.VERSE_XITSONGA))),
    )
    return "\n".join(
        f'@font-face {{ font-family: {family}; font-weight: {weight}; '
        f'src: url("{embedded_font(file, characters)}") format("woff"); }}'
        for family, weight, file, characters in definitions
    )


def page(title, content, classes=""):
    return (
        f'<article class="sheet {classes}"><header class="sheet-header">'
        f'<span class="wordmark">жиза</span><h2>{escape(title)}</h2></header>{content}</article>'
    )


def song_stanza(section, translation, offset=0):
    slots = "".join(
        f'<div class="song-line {variant}" data-field="{section}-{variant}" data-line="{index}"></div>'
        for index in range(offset, offset + len(translation))
        for variant in ("ru", "cue")
    )
    tsonga = "\n".join(escape(line) for line in translation)
    return (
        '<section class="stanza"><div class="song-columns">'
        f'<h4>Кири́ллица</h4><h4 class="cue">Трансли́т</h4>{slots}</div>'
        f'<p class="xitsonga" lang="ts">{tsonga}</p></section>'
    )


def picture_page():
    images = [
        f'<img src="{data_uri(object_svg(key).encode("utf-8"), "image/svg+xml")}" alt="">'
        for key in handout.PICTURES
    ]
    pronouns = "".join(
        f'<label class="pronoun"><span class="pronoun-word">{escape(russian)}</span>'
        f'<span class="cue">{escape(cue)}</span>'
        f'<input class="translation-field" id="pronoun-{key}" aria-label="Перево́д «{escape(russian)}»"'
        ' type="text" autocomplete="off" spellcheck="false">'
        '<span class="translation-copy" aria-hidden="true"></span></label>'
        for key, russian, cue in handout.PRONOUNS
    )
    return (
        f'<h3 class="picture-prompt" lang="en">{PICTURE_PROMPT}</h3>'
        f'<div class="pictures">{"".join(images[:3])}</div>'
        f'<div class="pictures">{"".join(images[3:])}</div>'
        f'<section class="pronouns"><h3>Местоиме́ния</h3><div class="pronoun-columns">{pronouns}</div></section>'
    )


def highlight(text, term, css_class):
    before, found, after = text.partition(term)
    assert found
    return f'{escape(before)}<span class="{css_class}">{escape(found)}</span>{escape(after)}'


def dialogue_group(group, classes=""):
    turns = []
    for russian, cue in group:
        original = (
            highlight(russian, handout.GLOSS, "gloss") if russian.endswith(handout.GLOSS)
            else escape(russian)
        )
        turns.append(f'<div class="turn"><p>{original}</p><p class="cue">{escape(cue)}</p></div>')
    return f'<section class="dialogue-group {classes}">{"".join(turns)}</section>'


def dialogue_page():
    quiz = "".join(f'<p>{highlight(question, "maswыna", "cue")}</p>' for question in handout.QUESTIONS)
    car = dialogue_group(handout.CAR, "car-dialogue")
    car = f'<div class="car">{car}<div class="car-quiz" lang="en">{quiz}</div></div>'
    left = car + "".join(dialogue_group(group) for group in handout.DIALOGUES_LEFT)
    right = "".join(dialogue_group(group) for group in handout.DIALOGUES_RIGHT)
    return f'<div class="dialogue-columns"><div>{left}</div><div>{right}</div></div>'


def build():
    chorus = song_stanza("chorus", handout.CHORUS_XITSONGA)
    verse = "".join(
        song_stanza("verse", stanza, offset)
        for offset, stanza in zip((0, len(handout.VERSE_XITSONGA[0])), handout.VERSE_XITSONGA, strict=True)
    )
    pages = (
        page(TITLES[0], f'<section class="song-section"><h3>Припе́в</h3>{chorus}</section>'
             f'<section class="song-section"><h3>Купле́т 1</h3>{verse}</section>', "song"),
        page(TITLES[1], picture_page()),
        page(TITLES[2], dialogue_page(), "dialogues"),
    )
    license_files = ("delagothicone-OFL.txt", "golostext-OFL.txt", "literata-OFL.txt")
    licenses = "\n".join((handout.FONTS / file).read_text(encoding="utf-8") for file in license_files)
    licenses = "\n".join(line.rstrip() for line in licenses.splitlines())
    palette = {
        "ink": handout.INK, "green": handout.GREEN, "blue": handout.BLUE,
        "orange": handout.ORANGE, "rust": handout.RUST, "line": handout.LINE,
        "dialogue-gap": f"{handout.DIALOGUE_GAP}pt",
    }
    variables = ":root { " + " ".join(f"--{key}: {value};" for key, value in palette.items()) + " }"
    html = TEMPLATE.read_text(encoding="utf-8")
    html = html.replace("/* FONTS */", font_styles()).replace("/* PALETTE */", variables)
    html = html.replace("<!-- FONT LICENSES -->", '<script type="text/plain" id="font-licenses">\n'
                        + licenses + "\n</script>")
    html = html.replace("<!-- PAGES -->", "\n".join(pages))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(html, encoding="utf-8")
    print(OUTPUT)


if __name__ == "__main__":
    build()
