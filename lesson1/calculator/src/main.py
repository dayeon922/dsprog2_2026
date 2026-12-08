import math
from dataclasses import field

import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


@ft.control
class ScientificButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_800
    color: ft.Colors = ft.Colors.WHITE
    # 1行に5個並べても文字が切れないように余白をなくす
    style: ft.ButtonStyle = field(default_factory=lambda: ft.ButtonStyle(padding=0))


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 350
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=20)

        # 科学計算モードの切り替えボタン
        self.mode_button = ft.TextButton(
            content="科学計算モード", on_click=self.toggle_mode
        )

        # 科学計算用のボタン（最初は非表示）
        self.scientific_panel = ft.Column(
            visible=False,
            controls=[
                ft.Row(
                    controls=[
                        ScientificButton(content="sin", on_click=self.button_clicked),
                        ScientificButton(content="cos", on_click=self.button_clicked),
                        ScientificButton(content="tan", on_click=self.button_clicked),
                        ScientificButton(content="π", on_click=self.button_clicked),
                        ScientificButton(content="e", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="log", on_click=self.button_clicked),
                        ScientificButton(content="ln", on_click=self.button_clicked),
                        ScientificButton(content="√", on_click=self.button_clicked),
                        ScientificButton(content="x²", on_click=self.button_clicked),
                        ScientificButton(content="x^y", on_click=self.button_clicked),
                    ]
                ),
            ],
        )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.mode_button, self.result],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                self.scientific_panel,
                ft.Row(
                    controls=[
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    def toggle_mode(self, e):
        self.scientific_panel.visible = not self.scientific_panel.visible
        self.mode_button.content = (
            "通常モード" if self.scientific_panel.visible else "科学計算モード"
        )
        self.update()

    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")
        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.new_operand:
                self.result.value = "0." if data == "." else data
                self.new_operand = False
            elif data == ".":
                # 小数点は1つだけ
                if "." not in str(self.result.value):
                    self.result.value = str(self.result.value) + data
            elif self.result.value == "0":
                self.result.value = data
            else:
                self.result.value = self.result.value + data

        elif data in ("+", "-", "*", "/", "x^y"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = "0"
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data == "=":
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()

        elif data == "%":
            self.result.value = float(self.result.value) / 100
            self.reset()

        elif data == "+/-":
            if float(self.result.value) > 0:
                self.result.value = "-" + str(self.result.value)

            elif float(self.result.value) < 0:
                self.result.value = str(
                    self.format_number(abs(float(self.result.value)))
                )

        elif data in ("sin", "cos", "tan", "log", "ln", "√", "x²"):
            # 計算途中の演算子は残すので、2 + sin30 = のような計算ができる
            self.result.value = self.calculate_scientific(
                float(self.result.value), data
            )
            self.new_operand = True

        elif data in ("π", "e"):
            self.result.value = math.pi if data == "π" else math.e
            self.new_operand = True

        self.update()

    def format_number(self, num):
        if not math.isfinite(num):
            return "Error"
        if num % 1 == 0 and abs(num) < 1e15:
            return int(num)
        else:
            return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)

        elif operator == "-":
            return self.format_number(operand1 - operand2)

        elif operator == "*":
            return self.format_number(operand1 * operand2)

        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)

        elif operator == "x^y":
            try:
                return self.format_number(math.pow(operand1, operand2))
            except (ValueError, OverflowError):
                return "Error"

    def calculate_scientific(self, num, function):
        # 三角関数の入力は「度（°）」
        try:
            if function == "sin":
                value = round(math.sin(math.radians(num)), 10)
            elif function == "cos":
                value = round(math.cos(math.radians(num)), 10)
            elif function == "tan":
                # tan90°, tan270° などは定義できない
                if num % 180 == 90:
                    return "Error"
                value = round(math.tan(math.radians(num)), 10)
            elif function == "log":
                value = math.log10(num)
            elif function == "ln":
                value = math.log(num)
            elif function == "√":
                value = math.sqrt(num)
            elif function == "x²":
                value = math.pow(num, 2)
            return self.format_number(value)
        except (ValueError, OverflowError):
            return "Error"

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    # create application instance
    calc = CalculatorApp()

    # add application's root control to the page
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)
