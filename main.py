from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

Window.clearcolor = (0.95, 0.96, 0.98, 1)


class CardBox(BoxLayout):
    def __init__(self, bg_color=(1, 1, 1, 1), radius=24, **kwargs):
        super().__init__(**kwargs)
        self.bg_color = bg_color
        self.radius = radius
        with self.canvas.before:
            Color(*self.bg_color)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self.radius])
        self.bind(pos=self._update_rect, size=self._update_rect)

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size


class RoundedButton(Button):
    def __init__(self, bg_color=(0.15, 0.45, 0.95, 1), radius=20, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.background_color = (0, 0, 0, 0)
        self.bg_color = bg_color
        self.radius = radius
        with self.canvas.before:
            Color(*self.bg_color)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self.radius])
        self.bind(pos=self._update_rect, size=self._update_rect)

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size


class WeightedCalcApp(App):
    def build(self):
        self.items = []
        root = BoxLayout(orientation='vertical', padding=24, spacing=18)

        header = Label(
            text='Калькулятор баллов',
            size_hint_y=None,
            height=60,
            font_size=42,
            bold=True,
            color=(0.12, 0.15, 0.22, 1)
        )
        root.add_widget(header)

        res_card = CardBox(bg_color=(0.13, 0.42, 0.92, 1), radius=28, size_hint_y=None, height=170, orientation='vertical', padding=15)
        self.result_title = Label(
            text='СРЕДНЕВЗВЕШЕННЫЙ БАЛЛ',
            font_size=24,
            color=(0.8, 0.88, 1, 1),
            size_hint_y=None,
            height=40
        )
        self.result_value = Label(
            text='0.00',
            font_size=68,
            bold=True,
            color=(1, 1, 1, 1)
        )
        res_card.add_widget(self.result_title)
        res_card.add_widget(self.result_value)
        root.add_widget(res_card)

        input_card = CardBox(bg_color=(1, 1, 1, 1), radius=24, size_hint_y=None, height=220, orientation='vertical', padding=18, spacing=14)
        
        fields_row = BoxLayout(spacing=14, size_hint_y=None, height=85)
        self.score_input = TextInput(
            hint_text='Оценка (5)',
            multiline=False,
            input_filter='float',
            font_size=34,
            halign='center',
            padding=[10, 22, 10, 10],
            background_normal='',
            background_color=(0.94, 0.95, 0.97, 1),
            foreground_color=(0.1, 0.1, 0.1, 1)
        )
        self.weight_input = TextInput(
            hint_text='Вес (1)',
            multiline=False,
            input_filter='float',
            font_size=34,
            halign='center',
            padding=[10, 22, 10, 10],
            background_normal='',
            background_color=(0.94, 0.95, 0.97, 1),
            foreground_color=(0.1, 0.1, 0.1, 1)
        )
        fields_row.add_widget(self.score_input)
        fields_row.add_widget(self.weight_input)
        input_card.add_widget(fields_row)

        btns_row = BoxLayout(spacing=14, size_hint_y=None, height=85)
        add_btn = RoundedButton(text='+ Добавить', font_size=32, bold=True, bg_color=(0.12, 0.72, 0.42, 1))
        add_btn.bind(on_press=self.add_item)

        clear_btn = RoundedButton(text='Очистить', font_size=32, bold=True, bg_color=(0.92, 0.3, 0.32, 1))
        clear_btn.bind(on_press=self.clear_items)

        btns_row.add_widget(add_btn)
        btns_row.add_widget(clear_btn)
        input_card.add_widget(btns_row)

        root.add_widget(input_card)

        list_card = CardBox(bg_color=(1, 1, 1, 1), radius=24, orientation='vertical', padding=16)
        scroll = ScrollView()
        self.list_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=10)
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        scroll.add_widget(self.list_layout)
        list_card.add_widget(scroll)
        root.add_widget(list_card)

        self.refresh_ui()
        return root

    def add_item(self, instance):
        s_txt = self.score_input.text.strip().replace(',', '.')
        w_txt = self.weight_input.text.strip().replace(',', '.')
        if not s_txt:
            return
        try:
            score = float(s_txt)
            weight = float(w_txt) if w_txt else 1.0
            if weight < 0:
                return
            self.items.append((score, weight))
            self.score_input.text = ''
            self.weight_input.text = ''
            self.refresh_ui()
        except ValueError:
            pass

    def delete_item(self, index):
        if 0 <= index < len(self.items):
            self.items.pop(index)
            self.refresh_ui()

    def clear_items(self, instance):
        self.items.clear()
        self.refresh_ui()

    def refresh_ui(self):
        self.list_layout.clear_widgets()
        if not self.items:
            self.result_value.text = '0.00'
            empty_lbl = Label(
                text='Список оценок пуст',
                font_size=28,
                color=(0.6, 0.65, 0.72, 1),
                size_hint_y=None,
                height=80
            )
            self.list_layout.add_widget(empty_lbl)
            return

        w_sum = sum(s * w for s, w in self.items)
        w_tot = sum(w for _, w in self.items)
        avg = w_sum / w_tot if w_tot > 0 else 0.0
        self.result_value.text = f'{avg:.2f}'

        for idx, (s, w) in enumerate(self.items):
            row = CardBox(bg_color=(0.96, 0.97, 0.99, 1), radius=16, size_hint_y=None, height=75, padding=[16, 8])
            lbl = Label(
                text=f'Оценка: [b]{s:g}[/b]   •   Вес: {w:g}',
                markup=True,
                font_size=30,
                color=(0.15, 0.18, 0.25, 1),
                halign='left',
                valign='middle'
            )
            lbl.bind(size=lbl.setter('text_size'))

            del_btn = RoundedButton(
                text='✕',
                font_size=28,
                bold=True,
                bg_color=(0.95, 0.85, 0.85, 1),
                color=(0.85, 0.2, 0.2, 1),
                size_hint=(None, None),
                size=(65, 58)
            )
            del_btn.bind(on_press=lambda inst, i=idx: self.delete_item(i))

            row.add_widget(lbl)
            row.add_widget(del_btn)
            self.list_layout.add_widget(row)


if __name__ == '__main__':
    WeightedCalcApp().run()
