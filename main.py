# -*- coding: utf-8 -*-
import os
from collections import OrderedDict

from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import get_color_from_hex

APP_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(APP_DIR, "Amiri-Regular.ttf")

if not os.path.isfile(FONT_PATH):
    FONT_PATH = os.path.join(APP_DIR, "fonts", "Amiri-Regular.ttf")

if os.path.isfile(FONT_PATH):
    LabelBase.register(name="JafrArabic", fn_regular=FONT_PATH)
    APP_FONT = "JafrArabic"
    print("JAFR_FONT_OK: " + FONT_PATH)
else:
    APP_FONT = "Roboto"
    print("JAFR_FONT_MISSING: " + FONT_PATH)


# Original calculation dictionaries and order from final_4_Fit_Win.py.
abjad_falaki_dict = {
    'ا': 1, 'ی': 1, 'ق': 1, 'غ': 1, 'ب': 2, 'ک': 2, 'ر': 2, 'ج': 3,
    'ل': 3, 'ش': 3, 'د': 4, 'م': 4, 'ت': 4, 'ه': 5, 'ن': 5, 'ث': 5,
    'و': 6, 'س': 6, 'خ': 6, 'ز': 7, 'ع': 7, 'ذ': 7, 'ح': 8, 'ف': 8,
    'ض': 8, 'ط': 9, 'ص': 9, 'ظ': 9
}

abjad_kabir_dict = {
    'ا': 1, 'ب': 2, 'ج': 3, 'د': 4, 'ه': 5, 'و': 6, 'ز': 7, 'ح': 8,
    'ط': 9, 'ی': 10, 'ک': 20, 'ل': 30, 'م': 40, 'ن': 50, 'س': 60,
    'ع': 70, 'ف': 80, 'ص': 90, 'ق': 100, 'ر': 200, 'ش': 300,
    'ت': 400, 'ث': 500, 'خ': 600, 'ذ': 700, 'ض': 800, 'ظ': 900,
    'غ': 1000
}

replace_dict = {
    'گ': 'ک', 'چ': 'ج', 'پ': 'ب', 'ژ': 'ز', 'ی': 'ی', 'ي': 'ی'
}

nad_ali_list = [
    'ن', 'ا', 'د', 'ع', 'ل', 'ی', 'م', 'ظ', 'ه', 'ر', 'ج', 'ب', 'ت',
    'و', 'ف', 'ک', 'غ', 'س', 'ص', 'ح', 'ق', 'ش', 'ض', 'ظ', 'ث', 'ز',
    'خ', 'ذ'
]

row_labels = [
    "حذف مکرر", "ابجد فلکی", "صدر موخر 1", "ابجد فلکی",
    "صدر موخر 2", "ابجد فلکی", "جمع اعداد", "مستحصله",
    "ابجد فلکی", "صدر موخر 3", "ابجد فلکی", "ابجد کبیر",
    "نصف کردن 1", "ابجد کبیر", "نصف کردن 2", "امتزاج حروف",
    "حذف مکرر", "صدر موخر 4", "صدر موخر 5", "نصف کردن 3"
]


def calculate_line(previous_line):
    result = []
    for i in range(len(previous_line) // 2):
        first = previous_line[-1 - i]
        last = previous_line[i]
        result.extend([first, last])

    if len(previous_line) % 2 == 1:
        result.append(previous_line[len(previous_line) // 2])

    return result


def insert_abjad_falaki_numbers(line):
    return [abjad_falaki_dict[letter] for letter in line]


def calculate_next_letter_from_table(previous_line, numbers_line):
    result = []
    for i in range(len(previous_line)):
        current_letter = previous_line[i]
        steps = int(numbers_line[i])
        index_of_current_letter = nad_ali_list.index(current_letter)
        new_index = (index_of_current_letter + steps - 1) % len(nad_ali_list)
        result.append(nad_ali_list[new_index])
    return result


def calculate_Nesf_1(numbers, abjad_dict):
    reverse_abjad = {value: key for key, value in abjad_dict.items()}
    result = []

    for number in numbers:
        if number == 1:
            new_value = list(abjad_dict.keys())[
                list(abjad_dict.values()).index(number)
            ]
        else:
            divided = number // 2
            is_fraction = number % 2 != 0

            if not is_fraction and divided in reverse_abjad:
                new_value = reverse_abjad[divided]
            else:
                values_list = list(abjad_dict.values())
                index_of_number = values_list.index(number)
                if index_of_number > 0:
                    new_value = list(abjad_dict.keys())[index_of_number - 1]
                else:
                    new_value = "؟"

        result.append(new_value)

    return result


def calculate_row_16(previous_line):
    if len(previous_line) % 2 == 1:
        middle_index = len(previous_line) // 2
        previous_line = (
            previous_line[:middle_index] +
            previous_line[middle_index + 1:]
        )

    middle = len(previous_line) // 2
    first_part = previous_line[:middle]
    second_part = previous_line[middle:]

    result = []
    for i in range(middle):
        result.append(first_part[i])
        result.append(second_part[i])

    return result


def remove_subsequent_duplicates(row):
    seen = set()
    result = []
    for letter in row:
        if letter not in seen:
            result.append(letter)
            seen.add(letter)
    return result


def process_text(text_content):
    for old, new in replace_dict.items():
        text_content = text_content.replace(old, new)

    letters_only = [char for char in text_content if char.isalpha()]
    filtered_letters = list(OrderedDict.fromkeys(letters_only))

    letter_counts = OrderedDict()
    for letter in filtered_letters:
        letter_counts[letter] = letter_counts.get(letter, 0) + 1

    unique_letters = [
        letter for letter, count in letter_counts.items() if count == 1
    ]

    if not unique_letters:
        return []

    unsupported = [
        letter for letter in unique_letters
        if letter not in abjad_falaki_dict
    ]
    if unsupported:
        raise ValueError(
            "حروف پشتیبانی‌نشده: " + "، ".join(unsupported)
        )

    all_lines = []

    # Rows 1 to 6.
    all_lines.append(unique_letters)
    abjad_falaki_numbers_line1 = insert_abjad_falaki_numbers(unique_letters)
    all_lines.append(abjad_falaki_numbers_line1)

    sadr_moakhar_1 = calculate_line(unique_letters)
    all_lines.append(sadr_moakhar_1)
    abjad_falaki_numbers_line2 = insert_abjad_falaki_numbers(sadr_moakhar_1)
    all_lines.append(abjad_falaki_numbers_line2)

    sadr_moakhar_2 = calculate_line(sadr_moakhar_1)
    all_lines.append(sadr_moakhar_2)
    abjad_falaki_numbers_line3 = insert_abjad_falaki_numbers(sadr_moakhar_2)
    all_lines.append(abjad_falaki_numbers_line3)

    # Rows 7 to 11.
    sum_result_line = [
        str(int(num1) + int(num2) + int(num3))
        for num1, num2, num3 in zip(
            abjad_falaki_numbers_line1,
            abjad_falaki_numbers_line2,
            abjad_falaki_numbers_line3
        )
    ]
    all_lines.append(sum_result_line)

    mostahsele = calculate_next_letter_from_table(
        sadr_moakhar_2, sum_result_line
    )
    all_lines.append(mostahsele)

    abjad_falaki_numbers_line4 = insert_abjad_falaki_numbers(mostahsele)
    all_lines.append(abjad_falaki_numbers_line4)

    sadr_moakhar_3 = calculate_line(mostahsele)
    all_lines.append(sadr_moakhar_3)

    abjad_falaki_numbers_line5 = insert_abjad_falaki_numbers(sadr_moakhar_3)
    all_lines.append(abjad_falaki_numbers_line5)

    # Rows 12 to 20. Preserve the original final table's exact ordering.
    abjad_kabir_numbers = [
        abjad_kabir_dict[letter] for letter in sadr_moakhar_3
    ]
    all_lines.append(abjad_kabir_numbers)

    nesf_1 = calculate_Nesf_1(abjad_kabir_numbers, abjad_kabir_dict)
    all_lines.append(nesf_1)

    abjad_kabir_numbers_row14 = [
        abjad_kabir_dict[letter] for letter in nesf_1
    ]
    all_lines.append(abjad_kabir_numbers_row14)

    nesf_2 = calculate_Nesf_1(
        abjad_kabir_numbers_row14[::1], abjad_kabir_dict
    )
    all_lines.append(nesf_2)

    emtezaj_horoof = calculate_row_16(nesf_2)
    all_lines.append(emtezaj_horoof)

    hazfe_mokarar_3 = remove_subsequent_duplicates(emtezaj_horoof)
    all_lines.append(hazfe_mokarar_3)

    sadr_moakhar_4 = calculate_line(hazfe_mokarar_3)
    all_lines.append(sadr_moakhar_4)

    sadr_moakhar_5 = calculate_line(sadr_moakhar_4)
    all_lines.append(sadr_moakhar_5)

    abjad_kabir_numbers6 = [
        abjad_kabir_dict[letter] for letter in sadr_moakhar_5
    ]
    nesf_3 = calculate_Nesf_1(
        abjad_kabir_numbers6[::1], abjad_kabir_dict
    )
    all_lines.append(nesf_3)

    return all_lines


def make_rtl(value):
    value = str(value)
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(value))
    except Exception:
        return value


class JafrApp(App):
    title = "جفر"

    def build(self):
        self.last_error = ""
        self.update_event = None

        root = BoxLayout(
            orientation="vertical",
            padding=(dp(8), dp(8)),
            spacing=dp(7)
        )

        header = Label(
            text=make_rtl("محاسبات جفر و ابجد"),
            font_name=APP_FONT,
            font_size="23sp",
            size_hint_y=None,
            height=dp(48),
            color=get_color_from_hex("#F1D9A7")
        )
        root.add_widget(header)

        self.input = TextInput(
            text="",
            hint_text=make_rtl("متن را اینجا وارد کنید"),
            multiline=True,
            font_name=APP_FONT,
            font_size="19sp",
            size_hint_y=None,
            height=dp(112),
            halign="right",
            padding=(dp(10), dp(10)),
            background_normal="",
            background_active="",
            background_color=get_color_from_hex("#F4F4F4"),
            foreground_color=get_color_from_hex("#151515"),
            hint_text_color=get_color_from_hex("#777777"),
            cursor_color=get_color_from_hex("#222222")
        )
        self.input.bind(text=self.on_text_changed)
        root.add_widget(self.input)

        self.status = Label(
            text=make_rtl("با نوشتن یا حذف حروف، جدول خودکار به‌روز می‌شود."),
            font_name=APP_FONT,
            font_size="14sp",
            size_hint_y=None,
            height=dp(34),
            color=get_color_from_hex("#E5E5E5")
        )
        root.add_widget(self.status)

        self.table_scroll = ScrollView(
            do_scroll_x=True,
            do_scroll_y=True,
            bar_width=dp(4),
            scroll_type=["bars", "content"]
        )
        self.table = GridLayout(
            cols=1,
            size_hint=(None, None),
            spacing=dp(1),
            padding=dp(1)
        )
        self.table.bind(
            minimum_width=self.table.setter("width"),
            minimum_height=self.table.setter("height")
        )
        self.table_scroll.add_widget(self.table)
        root.add_widget(self.table_scroll)

        return root

    def on_text_changed(self, instance, value):
        if self.update_event is not None:
            self.update_event.cancel()
        self.update_event = Clock.schedule_once(
            self.update_table, 0.12
        )

    def update_table(self, dt):
        self.table.clear_widgets()
        source = self.input.text

        if not source.strip():
            self.status.text = make_rtl(
                "با نوشتن یا حذف حروف، جدول خودکار به‌روز می‌شود."
            )
            return

        try:
            rows = process_text(source)
            if not rows:
                self.status.text = make_rtl(
                    "حرف قابل محاسبه‌ای در متن وجود ندارد."
                )
                return

            self.render_table(rows)
            self.status.text = make_rtl(
                "تعداد حروف استخراج‌شده: " + str(len(rows[0]))
            )
        except Exception as error:
            self.status.text = make_rtl(str(error))

    def render_table(self, rows):
        max_columns = max([len(row) for row in rows] or [0])
        cell_width = dp(48)
        label_width = dp(104)
        number_width = dp(30)
        row_height = dp(42)

        total_width = (
            max_columns * cell_width + label_width + number_width
        )
        self.table.width = total_width
        self.table.cols = 1

        for row_index, row_data in enumerate(rows):
            row_box = BoxLayout(
                orientation="horizontal",
                size_hint=(None, None),
                width=total_width,
                height=row_height,
                spacing=dp(1)
            )

            if row_index >= 17:
                row_color = "#D7EBD5"
            elif row_index % 2 == 0:
                row_color = "#D2D2D2"
            else:
                row_color = "#EEEEEE"

            # The original Tkinter table places data from right to left.
            # Reverse widget insertion to preserve that visual order.
            for value in reversed(row_data):
                cell = Label(
                    text=make_rtl(value),
                    font_name=APP_FONT,
                    font_size="15sp",
                    size_hint=(None, 1),
                    width=cell_width,
                    color=get_color_from_hex("#161616"),
                    halign="center",
                    valign="middle"
                )
                cell.canvas.before.clear()
                row_box.add_widget(self.make_cell(cell, row_color))

            label = Label(
                text=make_rtl(row_labels[row_index]),
                font_name=APP_FONT,
                font_size="13sp",
                size_hint=(None, 1),
                width=label_width,
                color=get_color_from_hex("#161616"),
                halign="center",
                valign="middle"
            )
            row_box.add_widget(self.make_cell(label, "#F0F0F0"))

            number = Label(
                text=str(row_index + 1),
                font_name=APP_FONT,
                font_size="13sp",
                size_hint=(None, 1),
                width=number_width,
                color=get_color_from_hex("#161616"),
                halign="center",
                valign="middle"
            )
            row_box.add_widget(self.make_cell(number, "#F0F0F0"))
            self.table.add_widget(row_box)

    def make_cell(self, label, color):
        from kivy.uix.widget import Widget
        from kivy.graphics import Color, Rectangle

        cell = BoxLayout(
            orientation="vertical",
            size_hint=(None, 1),
            width=label.width
        )
        with cell.canvas.before:
            Color(*get_color_from_hex(color))
            rect = Rectangle(pos=cell.pos, size=cell.size)

        def update_rect(instance, value):
            rect.pos = instance.pos
            rect.size = instance.size

        cell.bind(pos=update_rect, size=update_rect)
        label.size_hint = (1, 1)
        cell.add_widget(label)
        return cell


if __name__ == "__main__":
    JafrApp().run()
