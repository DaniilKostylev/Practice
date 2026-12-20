#!/usr/bin/env bash
# Создаёт отдельный учебный репозиторий. Передайте путь к новой папке.
set -eu

target=${1:-git-proba}
mkdir -- "$target"
cd -- "$target"

git --version
git init -b main
git config user.name "${PRACTICE_GIT_NAME:-Учебный пользователь}"
git config user.email "${PRACTICE_GIT_EMAIL:-student@example.com}"
git config --local --list

printf 'Обработчик анкет\n' > opisanie.txt
git add opisanie.txt
git commit -m 'Создать описание'
git status --short
printf 'Пример запуска: python main.py\n' >> opisanie.txt
git commit -am 'Добавить команду запуска'
git status --short
printf 'Имя;почта;телефон;группа\n' > primer.txt
git add primer.txt
git commit -m 'Добавить пример полей'
git status --short
git log -3 --oneline

touch secret.txt
mkdir __pycache__
touch __pycache__/primer.pyc
git status --short
printf 'secret.txt\n__pycache__/\n' > .gitignore
git status --short
git add .gitignore
git commit -m 'Игнорировать секреты и кэш Python'

printf 'Черновая строка\nЕщё одна правка\n' >> opisanie.txt
git diff
git restore opisanie.txt
git status --short

git switch -c notes
printf 'Кодировка файлов: UTF-8\n' >> opisanie.txt
git commit -am 'Указать кодировку'
git switch main
git merge --no-ff notes -m 'Добавить примечание о кодировке'

base=$(git rev-parse HEAD)
printf 'Формат анкет; разделитель — точка с запятой\n' > primer.txt
git commit -am 'Описать разделитель'
git switch -c example "$base"
printf 'Пример анкеты с четырьмя полями\n' > primer.txt
git commit -am 'Описать число полей'
git switch main
if git merge example; then
    printf 'Ожидался учебный конфликт\n' >&2
    exit 1
fi
git status --short
cat primer.txt
printf 'Анкета содержит четыре поля, разделённые точкой с запятой\n' > primer.txt
git add primer.txt
git commit -m 'Разрешить конфликт в описании примера'
git log --oneline --graph --all
