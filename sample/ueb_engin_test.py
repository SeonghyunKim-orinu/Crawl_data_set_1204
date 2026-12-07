import sys
from ueb_braille import UEBConverter, NemethConverter, NemethBacktranslator

sys.stdout.reconfigure(encoding="utf-8")   # Windows 콘솔에서 점자 출력이 깨지지 않게

ueb = UEBConverter()
print(ueb.text_to_braille("Hello world"))
print(ueb.text_to_braille("Hello world", grade=1))
print(ueb.braille_to_text("⠠⠓⠑⠇⠇⠕ ⠸⠺"))
print(ueb.convert_json({"grade": 2, "text": "Hello"}))


nemeth = NemethConverter()
print(nemeth.convert("x+y"))                 # '⠭⠬⠽'
print(nemeth.convert(r"\frac{1}{2}"))        # '⠹⠂⠌⠆⠼'
print(nemeth.convert(r"\sqrt{x}"))           # '⠜⠭⠻'
print(nemeth.wrap_with_switch("⠭⠬⠽"))        # '⠸⠩⠀⠭⠬⠽⠀⠸⠱' — a math island in prose

bt = NemethBacktranslator()
print(bt.backtranslate("⠹⠂⠌⠆⠼"))             # '1/2'
print(bt.to_latex("⠹⠂⠌⠆⠼"))                  # '\\frac{1}{2}'