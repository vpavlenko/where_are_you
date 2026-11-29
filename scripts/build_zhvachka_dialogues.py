"""Build the A4 dialogue sheet with ReportLab and uharfbuzz."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont, shapeStr
from reportlab.pdfgen.canvas import Canvas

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
LINE = "#c5d2c0"

CAR = (
    ("Како́го цве́та маши́на Па́ши? Бе́лая.", "Kakóva tsvhyéta maswы́na Paswы? Byélaya."),
    ("А маши́на Ми́ши? Она́ се́рая.", "A maswы́na Miswы? Aná syéraya."),
)
QUESTIONS = ("1. what is maswыna?", "2. is maswыna a “boy” or a “girl”?")
DIALOGUES_LEFT = (
    (
        ("— Где моя́ тетра́дь?", "— Gdzye mayá tsitrátsi?"),
        ("— Не зна́ю. А како́го она́ цве́та?", "— Nye znayu. A kakóva aná tsvhyéta?"),
        ("— Чёрная.", "— Córnaya."),
        ("— Э́то она́?", "— Eta aná?"),
        ("— Да, она́, спаси́бо!", "— Da, aná, pasiba!"),
    ),
    (
        ("— Э́то твоя́ си́няя ру́чка?", "— Eta tvhayá síniya rucka?"),
        ("— Да.", "— Da."),
        ("— Мо́жно?", "— Moжna?"),
        ("— Хорошо́, бери́.", "— Haraswó, birí."),
    ),
)
DIALOGUES_RIGHT = (
    (
        ("— Мо́жно кра́сную ру́чку?", "— Moжna krasnu rucku?"),
        ("— Да. Ой, а где она́?", "— Da. Oy, a gdzye aná?"),
        ("— В карма́нах? (eswikhwameni)", "— F karmánah?"),
        ("— То́чно! Нашла́. Бери́.", "— Tochna! Naswlá. Birí."),
    ),
    (("— Како́го цве́та со́лнце?", "— Kakóva tsvhyéta sontse?"),),
    (
        ("— Како́й твой но́мер?\nХочу́ написа́ть в Вотса́пе.",
         "— Kakóy tvhoy nómir?\nHacú napisátsi v Vhatsápi."),
    ),
    (
        ("— Паш, го игра́ть на у́лице?", "— Pasw, go igrátsi na úlitsы?"),
        ("— Го. Во что?", "— Go. Va swtó?"),
        ("— В футбо́л.", "— F fudból."),
        ("— Хорошо́, го.", "— Haraswó, go."),
    ),
)
WORDS = ("со́лнце", "голова́", "во́лосы", "жва́чка", "тетра́дь", "карма́н", "но́мер")


def write(canvas, text, x, top, size, font="Sans", color=INK):
    canvas.setFont(font, size)
    canvas.setFillColor(HexColor(color))
    if "\u0301" not in text:
        canvas.drawString(x, HEIGHT - top, text)
        return

    # Preserve the logical character order when the shaping moves an accent.
    actual_text = ("\ufeff" + text).encode("utf-16-be").hex()
    canvas.addLiteral(f"/Span << /ActualText <{actual_text}> >> BDC")
    canvas.drawString(x, HEIGHT - top, shapeStr(text, font, size))
    canvas.addLiteral("EMC")


def rule(canvas, top):
    canvas.setStrokeColor(HexColor(LINE))
    canvas.setLineWidth(0.55)
    canvas.line(MARGIN, HEIGHT - top, WIDTH - MARGIN, HEIGHT - top)


def paragraph(canvas, value, x, top, size, leading, color, indent=0):
    for row in value.splitlines():
        for line in simpleSplit(row, "Sans", size, COLUMN_WIDTH - indent):
            write(canvas, line, x + indent, top, size, color=color)
            top += leading
    return top


def dialogue(canvas, pairs, x, top):
    for russian, cue in pairs:
        top = paragraph(canvas, russian, x, top, 13, 16, INK)
        top = paragraph(canvas, cue, x, top, 11.1, 15, BLUE, indent=9)
        top += 7
    return top


def build():
    for name, filename in (
        ("Sans", "GolosText-Print-Regular-Stress.ttf"),
        ("Bold", "GolosText-Print-Bold-Stress.ttf"),
        ("Display", "DelaGothicOne-Regular.ttf"),
    ):
        pdfmetrics.registerFont(TTFont(name, str(FONTS / filename), shapable=True))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(str(OUTPUT), pagesize=A4, pageCompression=1, invariant=1, initialFontName="Sans")
    canvas.setTitle("жва́чка · Диало́ги")
    canvas.setViewerPreference("PrintScaling", "None")
    write(canvas, "жиза", MARGIN, 42, 13, "Display", GREEN)
    write(canvas, "Диало́ги", MARGIN, 92, 40, "Display")
    rule(canvas, 113)

    left = dialogue(canvas, CAR, MARGIN, 144)
    for question in QUESTIONS:
        left = paragraph(canvas, question, MARGIN, left, 11.4, 17, INK)
    for group in DIALOGUES_LEFT:
        left = dialogue(canvas, group, MARGIN, left + 12)

    right = 144
    for group in DIALOGUES_RIGHT:
        right = dialogue(canvas, group, RIGHT, right) + 12

    top = max(left, right) + 14
    assert top + 52 < HEIGHT - MARGIN
    rule(canvas, top)
    write(canvas, "Слова́", MARGIN, top + 24, 13, "Bold", GREEN)
    x = MARGIN
    for word in WORDS:
        write(canvas, word, x, top + 50, 12.6, "Bold")
        x += pdfmetrics.stringWidth(word, "Bold", 12.6) + 18

    canvas.showPage()
    canvas.save()
    print(OUTPUT)


if __name__ == "__main__":
    build()
