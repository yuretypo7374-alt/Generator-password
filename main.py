#Pydroid run kivy
import random
import string
from kivy.app import App
from kivy.core.clipboard import Clipboard
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.checkbox import CheckBox
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.slider import Slider
from kivy.uix.textinput import TextInput
from kivy.graphics import Color, RoundedRectangle
from kivy.clock import Clock

import db

BG = (0.98, 0.98, 0.98, 1)
CARD = (1, 1, 1, 1)
BLUE = (0.26, 0.52, 0.96, 1)
BLUE_DARK = (0.18, 0.40, 0.80, 1)
GREY = (0.45, 0.45, 0.45, 1)
TEXT = (0.13, 0.13, 0.13, 1)


def generate_password(length, use_digits, use_lower, use_upper, use_symbols):
    chars = ""
    if use_lower:
        chars += string.ascii_lowercase
    if use_upper:
        chars += string.ascii_uppercase
    if use_digits:
        chars += string.digits
    if use_symbols:
        chars += "!@#$%^&*()-_=+[]{};:,.?/"

    if not chars:
        chars = string.ascii_lowercase

    password = []
    if use_lower:
        password.append(random.choice(string.ascii_lowercase))
    if use_upper:
        password.append(random.choice(string.ascii_uppercase))
    if use_digits:
        password.append(random.choice(string.digits))
    if use_symbols:
        password.append(random.choice("!@#$%^&*()-_=+[]{};:,.?/"))

    while len(password) < length:
        password.append(random.choice(chars))

    random.shuffle(password)
    return "".join(password[:length])


def card(widget, bg=CARD):
    with widget.canvas.before:
        Color(*bg)
        rect = RoundedRectangle(pos=widget.pos, size=widget.size, radius=[dp(12)])
    widget.bind(
        pos=lambda *a: setattr(rect, "pos", widget.pos),
        size=lambda *a: setattr(rect, "size", widget.size),
    )
    return widget


class PasswordApp(App):
    def build(self):
        db.init_db()

        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        with root.canvas.before:
            Color(*BG)
            self.bg_rect = RoundedRectangle(pos=root.pos, size=root.size)
        root.bind(
            pos=lambda *a: setattr(self.bg_rect, "pos", root.pos),
            size=lambda *a: setattr(self.bg_rect, "size", root.size),
        )

        root.add_widget(Label(
            text="Генератор паролей",
            font_size=dp(22), bold=True,
            color=TEXT, size_hint_y=None, height=dp(50),
        ))

        result_card = card(BoxLayout(
            orientation="vertical", padding=dp(12), spacing=dp(8),
            size_hint_y=None, height=dp(120),
        ))
        self.result = TextInput(
            text="Нажмите «Сгенерировать»",
            readonly=True, font_size=dp(18),
            halign="center", multiline=False,
            background_color=(0.94, 0.94, 0.94, 1),
            foreground_color=TEXT,
        )
        result_card.add_widget(self.result)

        btn_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(8))
        self.gen_btn = Button(
            text="Сгенерировать", background_color=BLUE,
            background_normal="", color=(1, 1, 1, 1),
        )
        self.gen_btn.bind(on_release=self.generate)
        copy_btn = Button(
            text="Копировать", background_color=BLUE_DARK,
            background_normal="", color=(1, 1, 1, 1),
        )
        copy_btn.bind(on_release=self.copy)
        btn_row.add_widget(self.gen_btn)
        btn_row.add_widget(copy_btn)
        result_card.add_widget(btn_row)
        root.add_widget(result_card)

        settings_card = card(BoxLayout(
            orientation="vertical", padding=dp(12), spacing=dp(8),
            size_hint_y=None, height=dp(300),
        ))

        settings_card.add_widget(Label(
            text="Сложность", color=GREY, size_hint_y=None,
            height=dp(24), halign="left",
        ))
        diff_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(8))
        self.diff_buttons = {}
        for name in ("Простой", "Средний", "Сложный"):
            b = Button(
                text=name, background_normal="",
                background_color=(0.90, 0.90, 0.90, 1),
                color=TEXT,
            )
            b.bind(on_release=lambda inst, n=name: self.set_difficulty(n))
            diff_row.add_widget(b)
            self.diff_buttons[name] = b
        settings_card.add_widget(diff_row)

        self.len_label = Label(
            text="Длина: 16", color=TEXT,
            size_hint_y=None, height=dp(24),
        )
        settings_card.add_widget(self.len_label)
        self.slider = Slider(min=4, max=64, value=16, step=1)
        self.slider.bind(value=self.on_length)
        settings_card.add_widget(self.slider)

        self.checks = {}
        for key, label in (
            ("digits", "Цифры"),
            ("lower", "Строчные буквы"),
            ("upper", "Заглавные буквы"),
            ("symbols", "Символы"),
        ):
            row = BoxLayout(size_hint_y=None, height=dp(36))
            cb = CheckBox(active=True, color=BLUE)
            row.add_widget(cb)
            row.add_widget(Label(text=label, color=TEXT))
            settings_card.add_widget(row)
            self.checks[key] = cb

        root.add_widget(settings_card)

        root.add_widget(Label(
            text="История", color=GREY, size_hint_y=None,
            height=dp(24), halign="left",
        ))
        scroll = ScrollView()
        self.history_box = BoxLayout(
            orientation="vertical", spacing=dp(6),
            size_hint_y=None,
        )
        self.history_box.bind(
            minimum_height=self.history_box.setter("height")
        )
        scroll.add_widget(self.history_box)
        root.add_widget(scroll)

        clear_btn = Button(
            text="Очистить историю", size_hint_y=None, height=dp(40),
            background_normal="", background_color=(0.95, 0.85, 0.85, 1),
            color=(0.6, 0.1, 0.1, 1),
        )
        clear_btn.bind(on_release=self.clear_history)
        root.add_widget(clear_btn)

        self.set_difficulty("Средний")
        self.refresh_history()
        return root

    def set_difficulty(self, name):
        presets = {
            "Простой":  (8,  True, True,  False, False),
            "Средний":  (16, True, True,  True,  False),
            "Сложный":  (24, True, True,  True,  True),
        }
        length, digits, lower, upper, symbols = presets[name]
        self.slider.value = length
        self.checks["digits"].active = digits
        self.checks["lower"].active = lower
        self.checks["upper"].active = upper
        self.checks["symbols"].active = symbols
        for n, b in self.diff_buttons.items():
            b.background_color = BLUE if n == name else (0.90, 0.90, 0.90, 1)
            b.color = (1, 1, 1, 1) if n == name else TEXT

    def on_length(self, _, value):
        self.len_label.text = f"Длина: {int(value)}"

    def generate(self, *_):
        pwd = generate_password(
            int(self.slider.value),
            self.checks["digits"].active,
            self.checks["lower"].active,
            self.checks["upper"].active,
            self.checks["symbols"].active,
        )
        self.result.text = pwd
        strength = next(n for n, b in self.diff_buttons.items()
                        if b.background_color == BLUE)
        db.add_password(pwd, strength)
        self.refresh_history()

    def copy(self, *_):
        if self.result.text and not self.result.text.startswith("Нажмите"):
            Clipboard.copy(self.result.text)
            self.gen_btn.text = "Скопировано ✓"
            Clock.schedule_once(
                lambda dt: setattr(self.gen_btn, "text", "Сгенерировать"), 1.5
            )

    def refresh_history(self):
        self.history_box.clear_widgets()
        for pwd, strength, when in db.get_history():
            row = card(BoxLayout(
                orientation="horizontal", padding=dp(8), spacing=dp(6),
                size_hint_y=None, height=dp(44),
            ), bg=(0.96, 0.96, 0.96, 1))
            row.add_widget(Label(text=pwd, color=TEXT, font_size=dp(13)))
            row.add_widget(Label(
                text=strength, color=GREY, font_size=dp(11),
                size_hint_x=None, width=dp(70),
            ))
            row.add_widget(Label(
                text=when, color=GREY, font_size=dp(11),
                size_hint_x=None, width=dp(80),
            ))
            btn = Button(
                text="📋", size_hint_x=None, width=dp(40),
                background_normal="", background_color=BLUE,
            )
            btn.bind(on_release=lambda inst, p=pwd: Clipboard.copy(p))
            row.add_widget(btn)
            self.history_box.add_widget(row)

    def clear_history(self, *_):
        db.clear_history()
        self.refresh_history()


if __name__ == "__main__":
    PasswordApp().run()