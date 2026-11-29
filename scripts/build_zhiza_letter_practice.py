"""Build the two A4 spelling sheets for жиза."""

from collections import Counter

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from build_zhvachka_dialogues import BLUE, FONTS, HEIGHT, MARGIN, ROOT, WIDTH, heading, rule, write

OUTPUT = ROOT / "output/pdf/zhiza-letter-practice-a4.pdf"
COLUMN_GAP = 25
CELL_WIDTH = (WIDTH - 2 * MARGIN - 2 * COLUMN_GAP) / 3
LETTER_BLANK = 19
PENCIL_LINE = HexColor("#94968f")

# Russian words and practice prompts come from the жиза cognate sheets and classroom vocabulary.
# Store the selected items here so building the worksheet requires only the shared fonts and layout.
SHEETS = (
    (
        ("б", "с", "в"),
        (
            ("", "ана́н", "б", "banana"),
            ("те", "т", "с", "test"),
            ("ки́", "и", "в", "kiwi"),
            ("ко́", "мос", "с", "cosmos"),
            ("а", "ока́до", "в", "avocado"),
            ("анти", "ио́тик", "б", "antibiotic"),
            ("ла́", "а", "в", "lava"),
            ("", "лок", "б", "block"),
            ("так", "и́", "с", "taxi"),
            ("", "алко́н", "б", "balcony"),
            ("но", "", "с", "nose"),
            ("оли́", "ки", "в", "olives"),
        ),
        ("baobab", "tennis", "vitamin", "mamba", "atlas", "oval", "combo", "Simba", "Malawi"),
    ),
    (
        ("п", "у", "р"),
        (
            ("", "а́па", "п", "papa"),
            ("т", "але́т", "у", "toilet"),
            ("ка́ме", "а", "р", "camera"),
            ("", "аке́та", "р", "rocket"),
            ("ла́м", "а", "п", "lamp"),
            ("ми́ним", "м", "у", "minimum"),
            ("", "ниверсите́т", "у", "university"),
            ("но́ме", "", "р", "number"),
            ("су", "", "п", "soup"),
            ("", "лан", "п", "plan"),
            ("имм", "ните́т", "у", "immunity"),
            ("теа́т", "", "р", "theatre"),
        ),
        ("picnic", "minus", "robot", "impala", "status", "opera", "opponent", "monument", "transport"),
    ),
)


def cell_left(column):
    return MARGIN + column * (CELL_WIDTH + COLUMN_GAP)


def blank(canvas, x, top, width):
    canvas.setStrokeColor(PENCIL_LINE)
    canvas.setLineWidth(0.6)
    canvas.line(x, HEIGHT - top, x + width, HEIGHT - top)


def practice_page(canvas, letters, gaps, prompts):
    assert Counter(answer for _, _, answer, _ in gaps) == dict.fromkeys(letters, 4)
    heading(canvas, " · ".join(letters))
    write(canvas, "Вста́вь бу́кву", MARGIN, 149, 18, "Bold")
    for index, (before, after, _, cue) in enumerate(gaps):
        row, column = divmod(index, 3)
        x = cell_left(column)
        top = 187 + row * 51
        write(canvas, cue, x, top, 12, color=BLUE)
        word_top = top + 23
        write(canvas, before, x, word_top, 17)
        start = x + pdfmetrics.stringWidth(before, "Sans", 17)
        blank(canvas, start + 1, word_top + 2, LETTER_BLANK)
        write(canvas, after, start + LETTER_BLANK + 2, word_top, 17)

    rule(canvas, 400)
    write(canvas, "Пиши́ по-ру́сски", MARGIN, 441, 18, "Bold")
    for index, cue in enumerate(prompts):
        row, column = divmod(index, 3)
        x = cell_left(column)
        top = 485 + row * 101
        write(canvas, cue, x, top, 15, color=BLUE)
        blank(canvas, x, top + 40, CELL_WIDTH)


def build():
    for name, filename in (
        ("Sans", "GolosText-Print-Regular-Stress.ttf"),
        ("Bold", "GolosText-Print-Bold-Stress.ttf"),
        ("Display", "DelaGothicOne-Regular.ttf"),
    ):
        pdfmetrics.registerFont(TTFont(name, str(FONTS / filename), shapable=True))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(str(OUTPUT), pagesize=A4, invariant=1, pageCompression=1, initialFontName="Sans")
    canvas.setTitle("Орфогра́фия · жиза")
    canvas.setViewerPreference("PrintScaling", "None")
    for letters, gaps, prompts in SHEETS:
        practice_page(canvas, letters, gaps, prompts)
        canvas.showPage()
    canvas.save()
    print(OUTPUT)


if __name__ == "__main__":
    build()
