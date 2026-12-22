# Custom Stats

[![Power Trio — вклады и серии активности Bobr2610](https://raw.githubusercontent.com/Bobr2610/Custom_Stas/main/examples/power-trio/counter.gif)](https://github.com/Bobr2610/Custom_Stas/actions/workflows/update-counter.yml)

[Исходники Power Trio](themes/power-trio) · [Статичный PNG](counter.png) · [Все темы](themes)

## Обновление на GitHub

[GitHub Actions](.github/workflows/update-counter.yml) запускается ежедневно в 06:17 UTC и вручную через **Run workflow** в ветке `main`. Сборка получает статистику владельца репозитория и проверяет три анимации. Если проверка проходит, она одним коммитом обновляет GIF и PNG в `examples/launch-loop/`, `examples/beavers/` и `examples/power-trio/`, а также копию PNG Power Trio в корне. При ошибке остаётся предыдущая публикация.

## Power Trio

[Студийная сессия](examples/power-trio/counter.gif) · [PNG](examples/power-trio/counter.png) · [Слои](themes/power-trio/layers)

Барабан показывает число вкладов, гитара вокалиста — текущую серию, бас — рекордную. Для отдельной сборки используйте `python render.py --theme power-trio --user Bobr2610 --output dist/power-trio`.

В `layers/layout.json` для каждого слоя указаны X, Y, ширина кадра и число кадров. Слои накладываются в порядке записи. Команда `python tools/make_power_trio.py` собирает сцену из PNG. Флаг `--redraw` заново рисует исходные слои и заменяет ручные правки. После сборки повторите рендер.

## Запуск

Установите Python 3.11+ и Pillow из `requirements.txt`. Команда для трёх тем с актуальными данными:

```bash
python3 -m pip install -r requirements.txt
python3 render.py --theme beavers --theme launch-loop --theme power-trio --user Bobr2610 --output dist
```

Результат появится в `dist/beavers/` и `dist/launch-loop/`. Для одного пака передайте один `--theme`. Без этого параметра используется `active` из корневого `theme.toml`. Список паков выводит `python3 render.py --list`.

В Power Trio и Beavers первое число — общее число вкладов. В Launch Loop — публичные коммиты, найденные GitHub Search. Текущая и самая длинная серии измеряются в днях. Снимки в `examples/` можно открыть сразу.

## Менять картинки и координаты

Внутри каждого пака есть `theme.toml`. Для Beavers в нём есть размеры и координаты воды, стен, оси, колеса, бобров и теней. Для Launch Loop рядом хранятся панорама, площадка, лист ImageGen и отдельные состояния ракеты.

- Сменили слой или координаты сцены Beavers — выполните `python3 tools/make_beavers.py`.
- Сменили лист состояний ракеты — выполните `python3 tools/make_vehicle_states.py`, затем `python3 tools/make_launch_loop.py`.
- Сменили только координаты подписей или цифр — повторите `render.py`.
