# Custom Stats

[![Launch Loop — публичные коммиты и серии активности Bobr2610](https://raw.githubusercontent.com/Bobr2610/Custom_Stas/main/examples/launch-loop/counter.gif)](https://github.com/Bobr2610/Custom_Stas/actions/workflows/update-counter.yml)

Анимация Launch Loop показывает число публичных коммитов, текущую и самую длинную серии активности. В [профиле Bobr2610](https://github.com/Bobr2610) отображается тот же GIF.

[Исходники Launch Loop](themes/launch-loop) · [Статичный PNG](counter.png) · [Все темы](themes)

## Обновление на GitHub

[GitHub Actions](.github/workflows/update-counter.yml) запускается ежедневно в 06:17 UTC и вручную через **Run workflow** в ветке `main`. Сборка получает статистику владельца репозитория и проверяет обе анимации. Если проверка проходит, она одним коммитом обновляет GIF и PNG в `examples/launch-loop/` и `examples/beavers/`, а также копию PNG ракеты в корне. При ошибке остаётся предыдущая публикация.

## Запуск

Установите Python 3.11+ и Pillow из `requirements.txt`. Команда для обеих тем с актуальными данными:

```bash
python3 -m pip install -r requirements.txt
python3 render.py --theme beavers --theme launch-loop --user Bobr2610 --output dist
```

Результат появится в `dist/beavers/` и `dist/launch-loop/`. Для одного пака передайте один `--theme`. Без этого параметра используется `active` из корневого `theme.toml`. Список паков выводит `python3 render.py --list`.

В Beavers первое число — общее число вкладов. В Launch Loop — публичные коммиты, найденные GitHub Search. Текущая и самая длинная серии измеряются в днях. Снимки в `examples/` можно открыть сразу.

## Менять картинки и координаты

Внутри каждого пака есть `theme.toml`. Для Beavers в нём есть размеры и координаты воды, стен, оси, колеса, бобров и теней. Для Launch Loop рядом хранятся панорама, площадка, лист ImageGen и отдельные состояния ракеты.

- Сменили слой или координаты сцены Beavers — выполните `python3 tools/make_beavers.py`.
- Сменили лист состояний ракеты — выполните `python3 tools/make_vehicle_states.py`, затем `python3 tools/make_launch_loop.py`.
- Сменили только координаты подписей или цифр — повторите `render.py`.
