"""Build the one-page A4 жвачка handout with ReportLab and svglib."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from zhiza_lesson_illustrations import draw_object

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "handouts/fonts"
OUTPUT = ROOT / "output/pdf/zhvachka-a4.pdf"
WIDTH, HEIGHT = A4
MARGIN = 38
GUTTER = 25
COLUMN_WIDTH = (WIDTH - 2 * MARGIN - GUTTER) / 2
RIGHT = MARGIN + COLUMN_WIDTH + GUTTER
INK = "#151515"
GREEN = "#397020"
BLUE = "#00658a"
LINE = "#c5d2c0"

CHORUS = (
    "Жвачка на завтрак",
    "Кола на ужин",
    "Я так устала",
    "Ты мне не нужен",
)
VERSES = (
    (
        ("Солнце играло в твоих волосах", "Sontsы igrala f tvhaíh vhalasáh",
         "Dyambu a ri tlanga emisisi ya wena"),
        ("Это не страх, это точно не страх", "Eta nye strah, eta tochna nye strah",
         "A hi ku chava, hakunene a hi ku chava"),
        ("На улице день, в голове так темно", "Na úlitsы dzyeni, v galavyé tak tsimnó",
         "Ehandle i nhlikanhi, enhlokweni ku ni munyama lowukulu"),
        ("Это не зло, это было не зло", "Eta nye zlo, eta bыla nye zlo",
         "A hi vubihi, a ku nga ri vubihi"),
    ),
    (
        ("Прятал в карманах мою любовь", "Pryatal f karmanah mayú lyubofi",
         "A wu (mufana) tumbeta rirhandzu ra mina eswikhwameni swa wena"),
        ("Она не найдёт, она не нашла", "Aná nye naydzyót, aná nye naswlá",
         "A (nhwanyana) nge ri kumi, a nga ri kumanga"),
        ("Пишешь в тетради мой номер вновь", "Piswisw f tsitradzi moy nomir vnofi",
         "U (mufana) tlhela u tsala nomboro ya mina ebukwini ya switoloveto"),
        ("Она не придёт, а я пришла", "Aná nye pryidzyót, a ya pryiswlá",
         "A (nhwanyana) nge ti, kambe mina (nhwanyana) ndzi tile."),
    ),
)
EXERCISE = "Exercise. Recall names of these words:"
PICTURES = ("sun", "head", "hair", "notebook", "gum")
WORDS = ("солнце", "голова", "волосы", "жвачка", "тетрадь", "карман", "номер")
CAR = (
    "Какого цвета машина Паши? Белая.\nА машина Миши? Она серая.",
    "1. what is maswыna?",
    "2. is maswыna a “boy” or a “girl”?",
)
DIALOGUES_LEFT = (
    (
        "— Где моя тетрадь?",
        "— Не знаю. А какого она цвета?",
        "— Чёрная.",
        "— Это она?",
        "— Да, она, спасибо!",
    ),
    (
        "— Это твоя синяя ручка?",
        "— Да.",
        "— Можно?",
        "— Хорошо, бери.",
    ),
)
DIALOGUES_RIGHT = (
    (
        "— Можно красную ручку?",
        "— Да. Ой, а где она?",
        "— В карманах? (eswikhwameni)",
        "— Точно! Нашла. Бери.",
    ),
    ("— Какого цвета солнце?",),
    ("— Какой твой номер?\nХочу написать в Вотсапе.",),
    (
        "— Паш, го играть на улице?",
        "— Го. Во что?",
        "— В футбол.",
        "— Хорошо, го.",
    ),
)


def write(canvas, text, x, top, size, font="Sans", color=INK):
    canvas.setFont(font, size)
    canvas.setFillColor(HexColor(color))
    canvas.drawString(x, HEIGHT - top, text)


def lines(canvas, values, x, top, size, leading, font="Sans", color=INK):
    for value in values:
        wrapped = [
            line
            for paragraph in value.splitlines()
            for line in simpleSplit(paragraph, font, size, COLUMN_WIDTH - 8)
        ]
        for index, line in enumerate(wrapped):
            indent = 8 if index else 0
            write(canvas, line, x + indent, top, size, font, color)
            top += leading
    return top


def rule(canvas, top):
    canvas.setStrokeColor(HexColor(LINE))
    canvas.setLineWidth(0.55)
    canvas.line(MARGIN, HEIGHT - top, WIDTH - MARGIN, HEIGHT - top)


def song(canvas):
    write(canvas, "жиза", MARGIN, 42, 13, "Display", GREEN)
    write(canvas, "жвачка", MARGIN, 93, 44, "Display")
    rule(canvas, 113)

    for index, russian in enumerate(CHORUS):
        write(canvas, russian, MARGIN, 143 + index * 17, 12.6)
    write(canvas, EXERCISE, RIGHT, 143, 11.4, "Bold")
    for index, picture in enumerate(PICTURES):
        x = RIGHT + (index + 0.5) * COLUMN_WIDTH / len(PICTURES)
        draw_object(canvas, picture, x, HEIGHT - 175, 44)
    for stanza_index, stanza in enumerate(VERSES):
        for index, (russian, cue, _) in enumerate(stanza):
            top = 223 + stanza_index * 80 + index * 17
            write(canvas, russian, MARGIN, top, 12.6)
            write(canvas, cue, RIGHT, top, 11.5, color=BLUE)

    rule(canvas, 378)
    left = MARGIN
    gap = 18
    for word in WORDS:
        write(canvas, word, left, 404, 12.2, "Bold", GREEN)
        left += pdfmetrics.stringWidth(word, "Bold", 12.2) + gap


def dialogues(canvas):
    rule(canvas, 428)
    write(canvas, "Диалоги", MARGIN, 450, 13, "Bold")
    top = lines(canvas, CAR[:1], MARGIN, 474, 11.8, 14.5)
    top = lines(canvas, CAR[1:], MARGIN, top + 4, 11.1, 14.5, color=BLUE)
    for group in DIALOGUES_LEFT:
        top = lines(canvas, group, MARGIN, top + 8, 11.8, 14.5)
    assert top <= 688
    top = 474
    for group in DIALOGUES_RIGHT:
        top = lines(canvas, group, RIGHT, top, 11.8, 14.5) + 8
    assert top <= 688


def translation(canvas):
    rule(canvas, 687)
    write(canvas, "Xitsonga", MARGIN, 705, 13, "Bold", GREEN)
    for x, stanza in zip((MARGIN, RIGHT), VERSES, strict=True):
        top = lines(canvas, (row[2] for row in stanza), x, 722, 10.4, 13.5, "Literata")
        assert top - 13.5 <= HEIGHT - MARGIN


def build():
    for name, filename in (
        ("Sans", "GolosText-Print-Regular-Stress.ttf"),
        ("Bold", "GolosText-Print-Bold-Stress.ttf"),
        ("Display", "DelaGothicOne-Regular.ttf"),
        ("Literata", "Literata-Print-Regular.ttf"),
    ):
        pdfmetrics.registerFont(TTFont(name, str(FONTS / filename)))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(str(OUTPUT), pagesize=A4, pageCompression=1, invariant=1, initialFontName="Sans")
    canvas.setTitle("жвачка")
    canvas.setViewerPreference("PrintScaling", "None")
    song(canvas)
    dialogues(canvas)
    translation(canvas)
    canvas.showPage()
    canvas.save()
    print(OUTPUT)


if __name__ == "__main__":
    build()
