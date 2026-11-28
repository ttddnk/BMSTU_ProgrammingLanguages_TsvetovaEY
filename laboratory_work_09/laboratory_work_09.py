import re
#1
text1="17.10.26, пампампам 12.12.22, 13.11.2030, пупупу"
t1 = re.findall(r"(\d{2}\.\d{2}\.(?:\d{4}|\d{2}))", text1)
print(t1)

#2
text2="22.28 часов ночи, потом будет 22:29"
t2 = re.findall(r"\d{2}[.:]\d{2}", text2)
print(t2)

#3
text3="8, 800, -555, 35-35 +777 and kotiki"
t3 = re.findall(r"[+-]?\d+", text3)
print(t3)

#4
text4 = "66 98,7 3.14 -88 +67vibe minus 52"
t4 = re.findall(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", text4)
print(t4)

#5
text5 = "abc123def 42 x7y 0 007 3.14 тест99 100%"
t5 = re.findall(r"(?<!\d)[1-9]\d*(?!\d)", text5)
print(t5)

#6
text6 = "ПРИВЕТ мир аааБББввв HELLO World TEST123 ABCDEF"
t6 = re.findall(r"[А-ЯЁA-Z]+", text6)
print(t6)

#7
text7 = "abc1 тест2 5тест тест abc тест5x привет c1c"
t7 = re.findall(r"\b(?=\w*[А-Яа-яЁё]\w*\d)\w+\b", text7)
print(t7)

#8
text8 = "Привет мир Hello World 123Начало _Слово тест Ёлка Apple"
t8 = re.findall(r"\b[А-ЯЁA-Z]\w*", text8)
print(t8)

#9
text9 = "Арбуз ёжик окно мир Apple orange Elephant Игра"
t9 = re.findall(r"\b[АаЕеЁёИиОоУуЫыЭэЮюЯяAaIiEeOoUuYy]\w*", text9)
print(t9)


