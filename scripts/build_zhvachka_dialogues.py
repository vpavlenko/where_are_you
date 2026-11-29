"""Build the A4 song layout and exercises with ReportLab, uharfbuzz and svglib."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont, shapeStr
from reportlab.pdfgen.canvas import Canvas

from zhiza_lesson_illustrations import draw_object

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "handouts/fonts"
OUTPUT = ROOT / "output/pdf/zhvachka-dialogues-a4.pdf"
WIDTH, HEIGHT = A4
MARGIN = 38
GUTTER = 25
COLUMN_WIDTH = (WIDTH - 2 * MARGIN - GUTTER) / 2
RIGHT = MARGIN + COLUMN_WIDTH + GUTTER
INK = "#151515"
GREEN = "#397020"
BLUE = "#00658a"
ORANGE = "#994615"
RUST = "#8d4023"
LINE = "#c5d2c0"
DIALOGUE_GAP = 36

CAR = (
    ("— Како́го цве́та маши́на Па́ши?", "— Kakóva tsvhyéta maswы́na Paswы?"),
    ("— Бе́лая.", "— Byélaya."),
    ("— А маши́на Ми́ши?", "— A maswы́na Miswы?"),
    ("— Она́ се́рая.", "— Aná syéraya."),
)
QUESTIONS = ("1. what is maswыna?", "2. is maswыna a “boy” or a “girl”?")
GLOSS = "(eswikhwameni)"
DIALOGUES_LEFT = (
    (
        ("— Где моя́ тетра́дь?", "— Gdzye mayá tsitrátsi?"),
        ("— Не зна́ю. А како́го она́ цве́та?", "— Nye znayu. A kakóva aná tsvhyéta?"),
        ("— Чёрная.", "— Chórnaya."),
        ("— Э́то она́?", "— Eta aná?"),
        ("— Да, она́, спаси́бо!", "— Da, aná, pasiba!"),
    ),
    (
        ("— Э́то твоя́ си́няя ру́чка?", "— Eta tvhayá síniya ruchka?"),
        ("— Да.", "— Da."),
        ("— Мо́жно?", "— Moжna?"),
        ("— Хорошо́, бери́.", "— Haraswó, birí."),
    ),
)
DIALOGUES_RIGHT = (
    (
        ("— Мо́жно кра́сную ру́чку?", "— Moжna krasnu ruchku?"),
        ("— Да. Ой, а где она́?", "— Da. Oy, a gdzye aná?"),
        (f"— В карма́нах? {GLOSS}", "— F karmánah?"),
        ("— То́чно! Нашла́. Бери́.", "— Tochna! Naswlá. Birí."),
    ),
    (("— Како́го цве́та со́лнце?", "— Kakóva tsvhyéta sontse?"),),
    (
        ("— Како́й твой но́мер?\nХочу́ написа́ть в Вотса́пе.",
         "— Kakóy tvhoy nómir?\nHachú napisátsi v Vhatsápi."),
    ),
    (
        ("— Паш, го игра́ть на у́лице?", "— Pasw, go igrátsi na úlitsы?"),
        ("— Го. Во что?", "— Go. Va swtó?"),
        ("— В футбо́л.", "— F fudból."),
        ("— Хорошо́, го.", "— Haraswó, go."),
    ),
)
PICTURES = ("sun", "head", "hair", "notebook", "gum")
PRONOUNS = (
    ("ya", "я", "ya"),
    ("ty", "ты", "tы"),
    ("on", "он", "on"),
    ("ona", "она́", "aná"),
    ("ono", "оно́", "anó"),
)
CHORUS_XITSONGA = (
    "Chepisi hi xifihlulo,",
    "Coca-Cola hi xilalelo.",
    "Ndzi karhele ngopfu.",
    "Wena a ndzi ku lavi.",
)
VERSE_XITSONGA = (
    (
        "Dyambu a ri tlanga emisisi ya wena",
        "A hi ku chava, hakunene a hi ku chava",
        "Ehandle i nhlikanhi, enhlokweni ku ni munyama lowukulu",
        "A hi vubihi, a ku nga ri vubihi",
    ),
    (
        "A wu tumbeta rirhandzu ra mina eswikhwameni swa wena",
        "A nge ri kumi, a nga ri kumanga",
        "U tlhela u tsala nomboro ya mina ebukwini ya switoloveto",
        "A nge ti, kambe mina ndzi tile.",
    ),
)


def write(canvas, text, x, top, size, font="Sans", color=INK):
    canvas.setFont(font, size)
    canvas.setFillColor(HexColor(color))
    has_stress = "\u0301" in text
    if not has_stress and font != "Literata":
        canvas.drawString(x, HEIGHT - top, text)
        return

    # Preserve stress placement and word spacing when copying from the PDF.
    actual_text = ("\ufeff" + text).encode("utf-16-be").hex()
    canvas.addLiteral(f"/Span << /ActualText <{actual_text}> >> BDC")
    canvas.drawString(x, HEIGHT - top, shapeStr(text, font, size) if has_stress else text)
    canvas.addLiteral("EMC")


def rule(canvas, top):
    canvas.setStrokeColor(HexColor(LINE))
    canvas.setLineWidth(0.55)
    canvas.line(MARGIN, HEIGHT - top, WIDTH - MARGIN, HEIGHT - top)


def highlighted(canvas, text, term, color, x, top, size):
    before, match, after = text.partition(term)
    for span, span_color in ((before, INK), (match, color), (after, INK)):
        if span:
            write(canvas, span, x, top, size, color=span_color)
            x += pdfmetrics.stringWidth(span, "Sans", size)


def paragraph(canvas, value, x, top, size, leading, color, indent=0):
    for row in value.splitlines():
        for line in simpleSplit(row, "Sans", size, COLUMN_WIDTH - indent):
            write(canvas, line, x + indent, top, size, color=color)
            top += leading
    return top


def dialogue(canvas, pairs, x, top):
    for russian, cue in pairs:
        if russian.endswith(GLOSS):
            highlighted(canvas, russian, GLOSS, ORANGE, x, top, 13)
            top += 16
        else:
            top = paragraph(canvas, russian, x, top, 13, 16, INK)
        top = paragraph(canvas, cue, x, top, 11.1, 15, BLUE, indent=9)
        top += 7
    return top


def heading(canvas, title):
    write(canvas, "жиза", MARGIN, 42, 13, "Display", GREEN)
    write(canvas, title, MARGIN, 92, 40, "Display")
    rule(canvas, 113)


def song_stanza(canvas, translation, top):
    leading = 18
    write(canvas, "Кири́ллица", MARGIN, top, 12, "Bold")
    write(canvas, "Трансли́т", RIGHT, top, 12, "Bold", BLUE)
    canvas.setLineWidth(0.5)
    for x, color in ((MARGIN, "#a4a4a4"), (RIGHT, "#78a4b5")):
        canvas.setStrokeColor(HexColor(color))
        for index in range(len(translation)):
            y = HEIGHT - top - (index + 1) * leading
            canvas.line(x, y, x + COLUMN_WIDTH, y)

    top += len(translation) * leading + 23
    block_width = max(pdfmetrics.stringWidth(line, "Literata", 14) for line in translation)
    x = (WIDTH - block_width) / 2
    for index, line in enumerate(translation):
        write(canvas, line, x, top + index * 18, 14, "Literata", RUST)


def song(canvas):
    heading(canvas, "жва́чка")
    write(canvas, "Припе́в", MARGIN, 145, 17, "Bold")
    song_stanza(canvas, CHORUS_XITSONGA, 169)
    write(canvas, "Купле́т 1", MARGIN, 352, 17, "Bold")
    for index, stanza in enumerate(VERSE_XITSONGA):
        song_stanza(canvas, stanza, 376 + index * 178)


def exercises(canvas):
    heading(canvas, "Упражне́ние")
    write(canvas, "Exercise. Recall names of these words:", MARGIN, 154, 16, "Bold")
    pitch = (WIDTH - 2 * MARGIN) / 3
    for row, pictures in enumerate((PICTURES[:3], PICTURES[3:])):
        for index, picture in enumerate(pictures):
            x = WIDTH / 2 + (index - (len(pictures) - 1) / 2) * pitch
            draw_object(canvas, picture, x, HEIGHT - 258 - row * 168, 128)
    write(canvas, "Местоиме́ния", MARGIN, 530, 16, "Bold")
    gap = 14
    width = (WIDTH - 2 * MARGIN - gap * (len(PRONOUNS) - 1)) / len(PRONOUNS)
    for index, (_, russian, cue) in enumerate(PRONOUNS):
        x = MARGIN + index * (width + gap)
        center = x + width / 2
        ru_width = pdfmetrics.stringWidth(russian, "Bold", 13)
        cue_width = pdfmetrics.stringWidth(cue, "Sans", 11.1)
        write(canvas, russian, center - ru_width / 2, 560, 13, "Bold")
        write(canvas, cue, center - cue_width / 2, 577, 11.1, color=BLUE)
        canvas.setStrokeColor(HexColor("#a4a4a4"))
        canvas.setLineWidth(0.5)
        canvas.line(x, HEIGHT - 601, x + width, HEIGHT - 601)


def dialogues(canvas):
    heading(canvas, "Диало́ги")

    car_x = MARGIN + 12
    left = dialogue(canvas, CAR, car_x, 144)
    for question in QUESTIONS:
        highlighted(canvas, question, "maswыna", BLUE, car_x, left, 11.4)
        left += 17
    canvas.setStrokeColor(HexColor(GREEN))
    canvas.setLineWidth(1.5)
    canvas.line(MARGIN, HEIGHT - 132, MARGIN, HEIGHT - (left - 9))

    for group in DIALOGUES_LEFT:
        left = dialogue(canvas, group, MARGIN, left + DIALOGUE_GAP)

    right = 144
    for group in DIALOGUES_RIGHT:
        right = dialogue(canvas, group, RIGHT, right) + DIALOGUE_GAP
    assert max(left, right - DIALOGUE_GAP) < HEIGHT - MARGIN


def build():
    for name, filename in (
        ("Sans", "GolosText-Print-Regular-Stress.ttf"),
        ("Bold", "GolosText-Print-Bold-Stress.ttf"),
        ("Display", "DelaGothicOne-Regular.ttf"),
        ("Literata", "Literata-Print-Regular.ttf"),
    ):
        pdfmetrics.registerFont(TTFont(name, str(FONTS / filename), shapable=True))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(str(OUTPUT), pagesize=A4, pageCompression=1, invariant=1, initialFontName="Sans")
    canvas.setTitle("жва́чка · Упражне́ния")
    canvas.setViewerPreference("PrintScaling", "None")
    canvas.setViewerPreference("Duplex", "DuplexFlipLongEdge")
    for page in (song, exercises, dialogues):
        page(canvas)
        canvas.showPage()
    canvas.save()
    print(OUTPUT)


if __name__ == "__main__":
    build()
