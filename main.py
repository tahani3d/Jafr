# -*- coding: utf-8 -*-
import os
from collections import OrderedDict

from kivy.app import App
from kivy.core.clipboard import Clipboard
from kivy.metrics import dp
from kivy.resources import resource_add_path, resource_find
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

APP_DIR = os.path.dirname(os.path.abspath(__file__))
resource_add_path(APP_DIR)
FONT_PATH = resource_find("fonts/Amiri-Regular.ttf")
if not FONT_PATH:
    candidate_font = os.path.join(APP_DIR, "fonts", "Amiri-Regular.ttf")
    if os.path.isfile(candidate_font):
        FONT_PATH = candidate_font

# Fall back to the Android default font if the bundled font cannot be found.
UI_FONT = FONT_PATH if FONT_PATH and os.path.isfile(FONT_PATH) else "Roboto"

try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def rtl(value):
        return get_display(arabic_reshaper.reshape(str(value)))
except Exception:
    def rtl(value):
        return str(value)


FALAKI = {
    'ا':1,'ی':1,'ق':1,'غ':1,'ب':2,'ک':2,'ر':2,'ج':3,'ل':3,'ش':3,
    'د':4,'م':4,'ت':4,'ه':5,'ن':5,'ث':5,'و':6,'س':6,'خ':6,'ز':7,
    'ع':7,'ذ':7,'ح':8,'ف':8,'ض':8,'ط':9,'ص':9,'ظ':9
}

KABIR = {
    'ا':1,'ب':2,'ج':3,'د':4,'ه':5,'و':6,'ز':7,'ح':8,'ط':9,'ی':10,
    'ک':20,'ل':30,'م':40,'ن':50,'س':60,'ع':70,'ف':80,'ص':90,'ق':100,
    'ر':200,'ش':300,'ت':400,'ث':500,'خ':600,'ذ':700,'ض':800,'ظ':900,'غ':1000
}

REPLACE = {'گ':'ک','چ':'ج','پ':'ب','ژ':'ز','ی':'ی','ي':'ی'}
NAD_ALI = ['ن','ا','د','ع','ل','ی','م','ظ','ه','ر','ج','ب','ت','و','ف','ک','غ','س','ص','ح','ق','ش','ض','ظ','ث','ز','خ','ذ']

LABELS = [
    "حذف مکرر","ابجد فلکی","صدر موخر 1","ابجد فلکی","صدر موخر 2",
    "ابجد فلکی","جمع اعداد","مستحصله","ابجد فلکی","صدر موخر 3",
    "ابجد فلکی","ابجد کبیر","نصف کردن 1","ابجد کبیر","نصف کردن 2",
    "امتزاج حروف","حذف مکرر","صدر موخر 4","صدر موخر 5","نصف کردن 3"
]


def calculate_line(line):
    result = []
    for i in range(len(line) // 2):
        result.extend([line[-1-i], line[i]])
    if len(line) % 2:
        result.append(line[len(line) // 2])
    return result


def calculate_next(line, numbers):
    result = []
    for i, letter in enumerate(line):
        index = NAD_ALI.index(letter)
        result.append(NAD_ALI[(index + int(numbers[i]) - 1) % len(NAD_ALI)])
    return result


def calculate_half(numbers):
    reverse = {v:k for k,v in KABIR.items()}
    result = []
    for number in numbers:
        if number == 1:
            value = list(KABIR.keys())[list(KABIR.values()).index(number)]
        else:
            divided = number // 2
            if number % 2 == 0 and divided in reverse:
                value = reverse[divided]
            else:
                values = list(KABIR.values())
                index = values.index(number)
                value = list(KABIR.keys())[index-1] if index > 0 else "؟"
        result.append(value)
    return result


def calculate_row_16(line):
    if len(line) % 2:
        middle = len(line) // 2
        line = line[:middle] + line[middle+1:]
    middle = len(line) // 2
    first, second = line[:middle], line[middle:]
    result = []
    for i in range(middle):
        result.extend([first[i], second[i]])
    return result


def unique_again(line):
    seen, result = set(), []
    for letter in line:
        if letter not in seen:
            result.append(letter)
            seen.add(letter)
    return result


def calculate_all(source):
    for old, new in REPLACE.items():
        source = source.replace(old, new)

    letters = [c for c in source if c.isalpha()]
    letters = list(OrderedDict.fromkeys(letters))

    counts = OrderedDict()
    for c in letters:
        counts[c] = counts.get(c, 0) + 1
    letters = [c for c, count in counts.items() if count == 1]

    if not letters:
        raise ValueError("متن واردشده حرف قابل محاسبه ندارد.")

    invalid = [c for c in letters if c not in FALAKI]
    if invalid:
        raise ValueError("حروف پشتیبانی‌نشده: " + "، ".join(invalid))

    rows = [letters]
    f1 = [FALAKI[c] for c in letters]
    rows.append(f1)
    s1 = calculate_line(letters)
    rows.append(s1)
    f2 = [FALAKI[c] for c in s1]
    rows.append(f2)
    s2 = calculate_line(s1)
    rows.append(s2)
    f3 = [FALAKI[c] for c in s2]
    rows.append(f3)
    sums = [str(int(a) + int(b) + int(c)) for a, b, c in zip(f1, f2, f3)]
    rows.append(sums)
    most = calculate_next(s2, sums)
    rows.append(most)
    f4 = [FALAKI[c] for c in most]
    rows.append(f4)
    s3 = calculate_line(most)
    rows.append(s3)
    f5 = [FALAKI[c] for c in s3]
    rows.append(f5)
    k1 = [KABIR[c] for c in s3]
    rows.append(k1)
    half1 = calculate_half(k1)
    rows.append(half1)
    k2 = [KABIR[c] for c in half1]
    rows.append(k2)
    half2 = calculate_half(k2[::1])
    rows.append(half2)
    mix = calculate_row_16(half2)
    rows.append(mix)
    dedup = unique_again(mix)
    rows.append(dedup)
    s4 = calculate_line(dedup)
    rows.append(s4)
    s5 = calculate_line(s4)
    rows.append(s5)
    k3 = [KABIR[c] for c in s5]
    rows.append(k3)
    half3 = calculate_half(k3[::1])
    rows.append(half3)
    return rows


class JafrApp(App):
    title = "Jafr"

    def build(self):
        root = BoxLayout(
            orientation="vertical",
            padding=dp(8),
            spacing=dp(6)
        )

        root.add_widget(Label(
            text=rtl("محاسبات جفر و ابجد"),
            size_hint_y=None,
            height=dp(46),
            font_size="22sp",
            font_name=UI_FONT
        ))

        self.input_box = TextInput(
            hint_text=rtl("متن را وارد کنید"),
            multiline=True,
            size_hint_y=None,
            height=dp(110),
            font_size="19sp",
            font_name=UI_FONT,
            halign="right"
        )
        root.add_widget(self.input_box)

        buttons = BoxLayout(
            size_hint_y=None,
            height=dp(50),
            spacing=dp(5)
        )

        for caption, callback in [
            ("محاسبه", self.calculate),
            ("پاک کردن", self.clear),
            ("کپی نتایج", self.copy)
        ]:
            button = Button(
                text=rtl(caption),
                font_size="17sp",
                font_name=UI_FONT
            )
            button.bind(on_release=callback)
            buttons.add_widget(button)

        root.add_widget(buttons)

        self.status = Label(
            text="",
            size_hint_y=None,
            height=dp(38),
            font_size="15sp",
            font_name=UI_FONT
        )
        root.add_widget(self.status)

        self.scroll = ScrollView(do_scroll_x=True, do_scroll_y=True)
        self.grid = GridLayout(
            cols=1,
            size_hint=(None, None),
            spacing=dp(1)
        )
        self.grid.bind(minimum_height=self.grid.setter("height"))
        self.scroll.add_widget(self.grid)
        root.add_widget(self.scroll)

        self.rows = None
        return root

    def calculate(self, instance):
        try:
            self.rows = calculate_all(self.input_box.text)
            self.render_rows()
            self.status.text = rtl("محاسبه انجام شد")
        except Exception as error:
            self.rows = None
            self.grid.clear_widgets()
            self.status.text = rtl(str(error))

    def render_rows(self):
        self.grid.clear_widgets()
        columns = max(len(row) for row in self.rows)
        self.grid.width = dp(columns * 62 + 116)

        for index, row in enumerate(self.rows):
            line = BoxLayout(
                orientation="horizontal",
                size_hint=(None, None),
                width=self.grid.width,
                height=dp(44),
                spacing=dp(1)
            )

            for value in reversed(row):
                line.add_widget(Label(
                    text=rtl(value),
                    size_hint=(None, 1),
                    width=dp(58),
                    font_size="15sp",
                    font_name=UI_FONT,
                    color=(0.05, 0.05, 0.05, 1)
                ))

            line.add_widget(Label(
                text=rtl(LABELS[index]),
                size_hint=(None, 1),
                width=dp(100),
                font_size="13sp",
                font_name=UI_FONT,
                color=(0.05, 0.05, 0.05, 1)
            ))

            line.add_widget(Label(
                text=str(index + 1),
                size_hint=(None, 1),
                width=dp(24),
                font_size="13sp",
                font_name=UI_FONT,
                color=(0.05, 0.05, 0.05, 1)
            ))

            self.grid.add_widget(line)

    def clear(self, instance):
        self.input_box.text = ""
        self.grid.clear_widgets()
        self.status.text = ""
        self.rows = None

    def copy(self, instance):
        if not self.rows:
            self.status.text = rtl("ابتدا محاسبه را انجام دهید.")
            return

        lines = []
        for i, row in enumerate(self.rows):
            lines.append(
                str(i + 1) + ". " + LABELS[i] + ": " +
                " ".join(str(x) for x in row)
            )

        Clipboard.copy("\n".join(lines))
        self.status.text = rtl("نتایج کپی شد.")


if __name__ == "__main__":
    JafrApp().run()
