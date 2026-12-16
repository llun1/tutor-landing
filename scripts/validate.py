#!/usr/bin/env python3
"""Проверка разметки index.html перед деплоем."""
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent
html_path = root / "index.html"
html = html_path.read_text(encoding="utf-8")
errors = []

if not html.lstrip().lower().startswith("<!doctype html>"):
    errors.append("нет объявления <!DOCTYPE html>")
for tag in ("html", "head", "body"):
    if f"<{tag}" not in html.lower():
        errors.append(f"нет тега <{tag}>")
    if f"</{tag}>" not in html.lower():
        errors.append(f"нет закрывающего </{tag}>")

styles = re.findall(r"<style[^>]*>(.*?)</style>", html, re.S | re.I)
if not styles:
    errors.append("нет блока <style>")
for css in styles:
    clean = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    clean = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', "", clean)
    if clean.count("{") != clean.count("}"):
        errors.append("несбалансированные фигурные скобки в CSS")
    if clean.count("{") == 0:
        errors.append("в CSS нет правил")

for rel in re.findall(r'(?:src|href)="(images/[^"]+)"', html):
    if not (root / rel).is_file():
        errors.append(f"не найден файл {rel}")

if errors:
    print("Ошибки проверки HTML/CSS:")
    for err in errors:
        print(" -", err)
    sys.exit(1)
print("HTML/CSS validation passed")
