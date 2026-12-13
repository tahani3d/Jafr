# -*- coding: utf-8 -*-
from collections import OrderedDict

from kivy.app import App
from kivy.core.clipboard import Clipboard
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.gridlayout import GridLayout
from kivy.utils import get_color_from_hex

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except Exception:
    arabic_reshaper = None
    get_display = None


ABJAD_FALAKI = {
    'ا': 1, 'ی': 1, 'ق': 1, 'غ': 1, 'ب': 2, 'ک': 2, 'ر': 2, 'ج': 3,
    'ل': 3, 'ش': 3, 'د': 4, 'م': 4, 'ت': 4, 'ه': 5, 'ن': 5, 'ث': 5,
    'و': 6, 'س': 6, 'خ': 6, 'ز': 7, 'ع': 7, 'ذ': 7, 'ح': 8, 'ف': 8,
    'ض': 8, 'ط': 9, 'ص': 9, 'ظ': 9
}

ABJAD_KABIR = {
    'ا': 1, 'ب': 2, 'ج': 3, 'د': 4, 'ه': 5, 'و': 6, 'ز': 7, 'ح': 8,
    'ط': 9, 'ی': 10, 'ک': 20, 'ل': 30, 'م': 40, 'ن': 50, 'س': 60,
    'ع': 70, 'ف': 80, 'ص': 90, 'ق': 100, 'ر': 200, 'ش': 300,
    'ت': 400, 'ث': 500, 'خ': 600, 'ذ': 700, 'ض': 800, 'ظ': 900,
    'غ': 1000
}

REPLACE = {
    'گ': 'ک', 'چ': 'ج', 'پ': 'ب', 'ژ': 'ز', 'ی': 'ی', 'ي': 'ی',
    'ك': 'ک', 'آ': 'ا', 'أ': 'ا', 'إ': 'ا', 'ؤ': 'و', 'ئ': 'ی',
    'ة': 'ه'
}

NAD_ALI = [
    'ن', 'ا', 'د', 'ع', 'ل', 'ی', 'م', 'ظ', 'ه', 'ر', 'ج', 'ب',
    'ت', 'و', 'ف', 'ک', 'غ', 'س', 'ص', 'ح', 'ق', 'ش', 'ض', 'ظ',
    'ث', 'ز', 'خ', 'ذ'
]

ROW_LABELS = [
    "حذف مکرر", "ابجد فلکی", "صدر مؤخر ۱", "ابجد فلکی",
    "صدر مؤخر ۲", "ابجد فلکی", "جمع اعداد", "مستحصله",
    "ابجد فلکی", "صدر مؤخر ۳", "ابجد فلکی", "ابجد کبیر",
    "نصف کردن ۱", "ابجد کبیر", "نصف کردن ۲", "امتزاج حروف",
    "حذف مکرر", "صدر مؤخر ۴", "صدر مؤخر ۵", "نصف کردن ۳"
]


def display_fa(value):
    value = str(value)
    if arabic_reshaper is not None and get_display is not None:
        try:
            return get_display(arabic_reshaper.reshape(value))
        except Exception:
            return value
    return value


def calculate_line(previous_line):
    result = []
    for i in range(len(previous_line) // 2):
        result.extend([previous_line[-1 - i], previous_line[i]])
    if len(previous_line) % 2 == 1:
        result.append(previous_line[len(previous_line) // 2])
    return result


def calculate_next_letter(previous_line, numbers_line):
    result = []
    for i in range(len(previous_line)):
        current_letter = previous_line[i]
        steps = int(numbers_line[i])
        index = NAD_ALI.index(current_letter)
        result.append(NAD_ALI[(index + steps - 1) % len(NAD_ALI)])
    return result


def calculate_nesf(numbers):
    reverse_dict = dict((value, key) for key, value in ABJAD_KABIR.items())
    result = []
    values = list(ABJAD_KABIR.values())
    keys = list(ABJAD_KABIR.keys())

    for number in numbers:
        if number == 1:
            new_value = keys[values.index(number)]
        else:
            divided = number // 2
            is_fraction = number % 2 != 0
            if not is_fraction and divided in reverse_dict:
                new_value = reverse_dict[divided]
            else:
                index = values.index(number)
                if index > 0:
                    new_value = keys[index - 1]
                else:
                    new_value = "؟"
        result.append(new_value)
    return result


def calculate_row_16(previous_line):
    line = list(previous_line)
    if len(line) % 2 == 1:
        middle_index = len(line) // 2
        line = line[:middle_index] + line[middle_index + 1:]
    middle = len(line) // 2
    first_part = line[:middle]
    second_part = line[middle:]
    result = []
    for i in range(middle):
        result.append(first_part[i])
        result.append(second_part[i])
    return result


def remove_duplicates(row):
    seen = set()
    result = []
    for letter in row:
        if letter not in seen:
            result.append(letter)
            seen.add(letter)
    return result


def calculate_jafr(text_content):
    normalized = []
    for char in text_content:
        char = REPLACE.get(char, char)
        if char in ABJAD_FALAKI and char in ABJAD_KABIR:
            normalized.append(char)

    unique_letters = list(OrderedDict.fromkeys(normalized))
    letter_counts = OrderedDict()
    for letter in normalized:
        letter_counts[letter] = letter_counts.get(letter, 0) + 1
    unique_letters = [letter for letter, count in letter_counts.items() if count == 1]

    if not unique_letters:
        raise ValueError("متن واردشده حرف قابل محاسبه ندارد.")

    lines = []
    row1 = unique_letters
    row2 = [ABJAD_FALAKI[x] for x in row1]
    row3 = calculate_line(row1)
    row4 = [ABJAD_FALAKI[x] for x in row3]
    row5 = calculate_line(row3)
    row6 = [ABJAD_FALAKI[x] for x in row5]
    row7 = [str(a + b + c) for a, b, c in zip(row2, row4, row6)]
    row8 = calculate_next_letter(row5, row7)
    row9 = [ABJAD_FALAKI[x] for x in row8]
    row10 = calculate_line(row8)
    row11 = [ABJAD_FALAKI[x] for x in row10]
    row12 = [ABJAD_KABIR[x] for x in row10]
    row13 = calculate_nesf(row12)
    row14 = [ABJAD_KABIR[x] for x in row13]
    row15 = calculate_nesf(row14)
    row16 = calculate_row_16(row15)
    row17 = remove_duplicates(row16)
    row18 = calculate_line(row17)
    row19 = calculate_line(row18)
    row20 = calculate_nesf([ABJAD_KABIR[x] for x in row19])

    lines = [
        row1, row2, row3, row4, row5, row6, row7, row8, row9, row10,
        row11, row12, row13, row14, row15, row16, row17, row18, row19,
        row20
    ]
    return lines


class JafrApp(App):
    def build(self):
        self.title = "محاسبات جفر"
        self.rows_data = []

        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        root.add_widget(Label(
            text=display_fa("محاسبات جفر و ابجد"),
            size_hint_y=None, height=dp(42), font_size="22sp",
            color=get_color_from_hex("#243047")
        ))

        self.input_box = TextInput(
            hint_text="متن یا نام را وارد کنید",
            multiline=False, halign="right", size_hint_y=None,
            height=dp(52), font_size="19sp",
            background_color=get_color_from_hex("#F1F4F8"),
            foreground_color=get_color_from_hex("#172033"),
            cursor_color=get_color_from_hex("#243047")
        )
        root.add_widget(self.input_box)

        actions = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        calc_button = Button(
            text=display_fa("محاسبه"),
            background_normal="", background_color=get_color_from_hex("#315C85")
        )
        calc_button.bind(on_release=self.calculate)
        clear_button = Button(
            text=display_fa("پاک کردن"),
            background_normal="", background_color=get_color_from_hex("#697586")
        )
        clear_button.bind(on_release=self.clear_all)
        copy_button = Button(
            text=display_fa("کپی نتیجه"),
            background_normal="", background_color=get_color_from_hex("#39745B")
        )
        copy_button.bind(on_release=self.copy_result)
        actions.add_widget(calc_button)
        actions.add_widget(clear_button)
        actions.add_widget(copy_button)
        root.add_widget(actions)

        self.status = Label(
            text=display_fa("برای شروع، متن را وارد و محاسبه را انتخاب کنید."),
            size_hint_y=None, height=dp(34), font_size="13sp",
            color=get_color_from_hex("#596579")
        )
        root.add_widget(self.status)

        scroll = ScrollView(do_scroll_x=True, do_scroll_y=True)
        self.table = GridLayout(
            cols=1, spacing=dp(3), size_hint_y=None,
            size_hint_x=None, width=dp(900), padding=dp(2)
        )
        self.table.bind(minimum_height=self.table.setter("height"))
        scroll.add_widget(self.table)
        root.add_widget(scroll)
        return root

    def calculate(self, instance):
        try:
            self.rows_data = calculate_jafr(self.input_box.text)
            self.show_table(self.rows_data)
            self.status.text = display_fa("محاسبه با موفقیت انجام شد.")
        except Exception as error:
            self.rows_data = []
            self.table.clear_widgets()
            self.status.text = display_fa(str(error))

    def show_table(self, data):
        self.table.clear_widgets()
        for index, row in enumerate(data):
            line = BoxLayout(
                orientation="horizontal", size_hint_y=None,
                height=dp(52), spacing=dp(2)
            )
            label_color = "#DDF0E2" if index in (17, 18, 19) else (
                "#E8EDF3" if index % 2 == 0 else "#F4F6F9"
            )
            name = Label(
                text=display_fa(ROW_LABELS[index]),
                size_hint_x=None, width=dp(125), font_size="13sp",
                color=get_color_from_hex("#182334"),
                halign="center", valign="middle",
                text_size=(dp(120), None),
                background_color=get_color_from_hex(label_color)
            )
            line.add_widget(name)
            values_text = "   ".join([str(x) for x in row])
            values = Label(
                text=display_fa(values_text),
                size_hint_x=None, width=max(dp(760), dp(18) * len(values_text)),
                font_size="15sp", color=get_color_from_hex("#172033"),
                halign="right", valign="middle",
                text_size=(None, dp(48))
            )
            line.add_widget(values)
            self.table.add_widget(line)

    def clear_all(self, instance):
        self.input_box.text = ""
        self.rows_data = []
        self.table.clear_widgets()
        self.status.text = display_fa("متن پاک شد.")

    def copy_result(self, instance):
        if not self.rows_data:
            self.status.text = display_fa("ابتدا محاسبه را انجام دهید.")
            return
        output = []
        for index, row in enumerate(self.rows_data):
            output.append(ROW_LABELS[index] + ": " + " ".join([str(x) for x in row]))
        Clipboard.copy("\n".join(output))
        self.status.text = display_fa("نتیجه در کلیپ‌بورد کپی شد.")


if __name__ == "__main__":
    JafrApp().run()
