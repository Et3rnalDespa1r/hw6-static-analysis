# Результаты проверок

Среда — локальный запуск.

## 1. Black

Команда — `black --check --diff src tests`

Код возврата — **0**

```text
All done! ✨ 🍰 ✨
17 files would be left unchanged.
```

## 2. Flake8

Команда — `flake8 src --extend-ignore=CCR001`

Код возврата — **0**

```text
(консольный вывод отсутствует)
```

## 3. Когнитивная сложность

Команда — `flake8 src --select=CCR001 --max-cognitive-complexity=7`

Код возврата — **0**

```text
(консольный вывод отсутствует)
```

## 4. Pyrefly

Команда — `pyrefly check`

Код возврата — **0**

```text
 INFO Checking project configured at `./pyrefly.toml`
 INFO 0 errors
```

## 5. Vulture

Команда — `vulture src vulture_whitelist.py`

Код возврата — **0**

```text
(консольный вывод отсутствует)
```

## 6. Bandit

Команда — `bandit -r src`

Код возврата — **0**

```text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.6
Run started:2026-12-13 11:29:35.950175+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 579
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 3

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
```

## 7. pytest

Команда — `python -m pytest -q`

Код возврата — **0**

```text
........................................................................ [ 94%]
....                                                                     [100%]
76 passed in 5.88s
```
