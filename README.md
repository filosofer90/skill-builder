# skill-builder

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

Русскоязычный скил для Claude Code и Codex. Помогает превратить удачный разбор задачи в инструкцию для следующей сессии, проверить её на примерах и собрать файл `.skill`.

[English summary](#english) · [Установка](#установка) · [Примеры](#примеры) · [Проверка](#проверка)

## Когда пригодится

После долгой отладки хочется сохранить то, что сработало. Скил выделяет ключевую находку, проверенные шаги, неудачные подходы и признаки успеха. Затем проверяет, стоит ли создать новый скил, дополнить существующий или оставить короткую заметку.

Например, команда выяснила, почему импорт CSV теряет первый столбец. Из переписки можно извлечь способ определить кодировку, минимальный пример и проверку результата. Исходный клиентский файл и историю разговора для этого сохранять не нужно.

## Установка

### Claude Code

Введи обе команды по очереди в Claude Code.

```text
/plugin marketplace add filosofer90/skill-builder
/plugin install skill-builder@skill-builder
```

После установки открой новую сессию. В списке команд найди `/skill-builder:skill-builder`.

### Codex и другие агенты

Скил находится в [skills/skill-builder](skills/skill-builder). Для Codex склонируй репозиторий и подключи этот каталог в пользовательскую папку скилов. Если каталог с таким именем уже существует, сначала проверь, куда он ведёт. Для других клиентов используй их каталог обнаружения Agent Skills.

**macOS и Linux**

```sh
git clone https://github.com/filosofer90/skill-builder.git
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD/skill-builder/skills/skill-builder" "$HOME/.agents/skills/skill-builder"
```

**Windows PowerShell**

В некоторых версиях Codex ссылка на весь каталог в Windows не попадает в список скилов. Для обычной установки скопируй каталог в профиль.

```powershell
git clone https://github.com/filosofer90/skill-builder.git
$skills = Join-Path $HOME '.agents/skills'
New-Item -ItemType Directory -Path $skills -Force | Out-Null
$source = (Resolve-Path './skill-builder/skills/skill-builder').Path
$target = Join-Path $skills 'skill-builder'
if (Test-Path -LiteralPath $target) { throw 'Каталог уже существует' }
Copy-Item -LiteralPath $source -Destination $target -Recurse
```

Открой новую сессию Codex и вызови `$skill-builder`. Для обновления выполни `git pull --ff-only` в клоне. Если установил копию, сначала сохрани свои изменения и замени копию обновлённой папкой.

**Один источник для двух клиентов.** Чтобы Claude Code использовал установленный в Codex скил, подключи `~/.claude/skills/skill-builder` к `~/.agents/skills/skill-builder` через ссылку на каталог. В этом случае пропусти установку через маркетплейс Claude, иначе получишь две команды.

Если для разработки используешь жёсткую ссылку на `SKILL.md` в Windows, проверь её после обновления. Git и некоторые редакторы заменяют файл целиком. В этом случае ссылку нужно создать заново. Команда `fsutil hardlink list` с путём к файлу показывает, какие имена относятся к одному файлу.

## Примеры

- «Сделай из этого разбора скил для всех проектов. Сохрани ошибки и способы проверить результат».
- «Дополни существующий скил по итогам нашей работы. Покажи, какие шаги мы действительно проверили».
- «Сравни две версии скила на одинаковых примерах. Покажи, где новая версия ошибается».
- «Проверь скил и собери .skill в отдельной папке. Ничего не публикуй».

## Проверка

Для чтения инструкций Python не требуется. Для утилит нужны Python 3.10+ и PyYAML. В активированном виртуальном окружении из корня репозитория выполни команды ниже.

```sh
python -m pip install -r requirements.txt
python -X utf8 tests/smoke.py
```

Тест проверяет формат скила, отклонение ошибочных примеров, содержимое архива, сравнение двух наборов результатов и генерацию HTML. Он использует временную папку и обходится без запросов к моделям.

Чтобы проверить свой скил и собрать архив, перейди в каталог инструментов. Подставь пути к скилу и новой папке для результата.

```sh
cd skills/skill-builder
python -X utf8 -m scripts.quick_validate /path/to/my-skill
python -X utf8 -m scripts.package_skill /path/to/my-skill /path/to/dist
```

Перед передачей архива проверь его содержимое. Валидатор проверяет структуру, а автоматическое срабатывание и качество ответов требуют отдельных примеров. Не добавляй в тесты секреты, переписку и данные клиентов.

## Что внутри

| Путь в каталоге скила | Назначение |
| --- | --- |
| [SKILL.md](skills/skill-builder/SKILL.md) | Выбор места, извлечение опыта, создание и проверка |
| [evals](skills/skill-builder/evals) | Три примера для оценки самого скила |
| [agents](skills/skill-builder/agents) | Оценка по критериям, слепое сравнение и анализ ошибок |
| [references](skills/skill-builder/references) | Форматы данных и проверка срабатывания |
| [scripts](skills/skill-builder/scripts) | Валидация, сводные результаты, настройка описания и упаковка |
| [eval-viewer](skills/skill-builder/eval-viewer) | Просмотр результатов и статический HTML-отчёт |

Дополнительная [проверка описания](skills/skill-builder/references/trigger-tests.md) запускает Claude CLI и может расходовать лимит аккаунта. Её выполняют только по отдельному запросу на обезличенных примерах. HTML-просмотрщик может загружать шрифты Google и библиотеку SheetJS с CDN.

## Происхождение

Основан на [skill-creator от Anthropic](https://github.com/anthropics/skills/tree/main/skills/skill-creator). В этой версии добавлены разбор опыта сессии, выбор между личным и проектным размещением, инструкции для двух клиентов, проверки структуры и ограничения упаковки. При разработке также использованы рекомендации [Skill Creator от OpenAI](https://github.com/openai/skills/tree/main/skills/.system/skill-creator). Скрипты OpenAI в состав пакета не входят. Подробности в [NOTICE](NOTICE) и [истории изменений](CHANGELOG.md).

## English

Skill Builder is a Russian-language Agent Skill for Claude Code and Codex. Turn a solved task into a reusable workflow, improve an existing skill, compare outputs and package a reviewed skill. Install via the Claude Code marketplace or link `skills/skill-builder` into your client's skills directory. Local tools require Python 3.10+ and PyYAML. Automated trigger testing is optional and uses the Claude CLI.

[Apache License 2.0](LICENSE)
