# Custom Stats

Генератор анимированных счётчиков для профиля GitHub. Один скрипт собирает **GIF и PNG** в пяти стилях. Можно загрузить статистику по логину или подставить свои числа для проверки макета.

[Галерея](#галерея) · [Быстрый старт](#быстрый-старт) · [Добавление в профиль](#добавление-в-профиль) · [Автообновление](#автообновление) · [Настройка тем](#настройка-тем)

## Галерея

Нажмите на картинку, чтобы открыть анимацию. Для Orbital Ops и Silicon Lab ссылка ведёт на анимированный фон без чисел.

| Превью | Тема и команда | Обновление |
| --- | --- | --- |
| [<img src="examples/beavers/counter.png" width="320" alt="Бобры, водопад и мельничное колесо">](examples/beavers/counter.gif) | **[Beavers](themes/beavers)**<br>Серия в центре мельничного колеса, остальные числа на деревянных табличках.<br>`--theme beavers` | Ежедневно |
| [<img src="examples/launch-loop/counter.png" width="320" alt="Ракета и панель телеметрии">](examples/launch-loop/counter.gif) | **[Launch Loop](themes/launch-loop)**<br>Ракета взлетает и возвращается на площадку. Показатели появляются по ходу полёта.<br>`--theme launch-loop` | Ежедневно |
| [<img src="themes/orbital/preview.png" width="320" alt="Орбитальная панель с индикаторами">](themes/orbital/background.gif) | **[Orbital Ops](themes/orbital)**<br>Космическая панель с движущимся маяком.<br>`--theme orbital` | Локально |
| [<img src="examples/power-trio/counter.png" width="320" alt="Три музыканта за студийным стеклом">](examples/power-trio/counter.gif) | **[Power Trio](themes/power-trio)**<br>Числа на барабане и гитарах. Названия показателей над музыкантами.<br>`--theme power-trio` | Ежедневно |
| [<img src="themes/silicon/preview.png" width="320" alt="Микросхема и дорожки печатной платы">](themes/silicon/background.gif) | **[Silicon Lab](themes/silicon)**<br>Импульсы бегут по дорожкам печатной платы.<br>`--theme silicon` | Локально |

Все темы показывают текущую и рекордную серии активности в днях. Третий показатель — общее число вкладов на GitHub. В **Launch Loop** вместо него отображается число публичных коммитов по данным GitHub Search. Поэтому значения в разных темах могут отличаться.

## Быстрый старт

Из корня репозитория запустите команды с Python 3.11 или новее. Для обработки изображений используется [Pillow](requirements.txt).

```bash
python -m pip install -r requirements.txt
python render.py --list
python render.py --theme beavers --user Bobr2610 --output dist/beavers
```

Замените `Bobr2610` на нужный логин. Команда создаст `dist/beavers/counter.gif` и `dist/beavers/counter.png`. Без `--theme` скрипт выберет тему из поля `active` в [theme.toml](theme.toml).

### Сборка нескольких тем

Повторите `--theme` для каждой темы. При выборе нескольких тем скрипт сам создаёт для них подпапки в каталоге вывода.

```bash
python render.py --theme beavers --theme launch-loop --theme orbital --theme power-trio --theme silicon --user Bobr2610 --output dist
```

### Проверка без сети

Вместо `--user` передайте три числа в порядке `TOTAL CURRENT LONGEST`. Например, эта команда покажет 1 284 вклада, текущую серию в 12 дней и рекорд в 37 дней.

```bash
python render.py --theme silicon --values 1284 12 37 --output dist/silicon
```

## Добавление в профиль

Для собственного обновляемого счётчика сделайте форк, включите Actions и запустите первую сборку в ветке `main`. Затем вставьте в README профиля ссылку на готовый файл в своём форке.

```html
<img src="https://raw.githubusercontent.com/USER/Custom_Stas/main/examples/beavers/counter.gif" width="400" alt="Статистика GitHub">
```

Замените `USER` на свой логин, а `beavers` — на папку нужной темы из [examples](examples). Для статичной картинки замените `counter.gif` на `counter.png`. Если вы переименовали форк, измените и `Custom_Stas` в ссылке.

## Автообновление

[Build Custom Stats](.github/workflows/update-counter.yml) запускается по расписанию раз в сутки в **06:17 UTC**. Для ручного запуска откройте **Actions → Build Custom Stats → Run workflow** и выберите `main`.

За один запуск скрипт получает статистику владельца репозитория, собирает Beavers, Launch Loop и Power Trio, затем [проверяет файлы](tools/check_counters.py). При успешной проверке изменившиеся GIF и PNG публикуются одним коммитом в `examples/`. Корневой [counter.png](counter.png) дублирует PNG Power Trio. При ошибке сборки остаётся последняя успешная публикация.

Для публикации нужен доступ `contents: write`. Выбор темы в корневом `theme.toml` влияет только на запуск без `--theme`. Список тем в Actions и ссылка в профиле задаются отдельно.

## Настройка тем

[render.py](render.py) накладывает статистику на готовые фоны. В каждой папке [themes](themes) есть свой `theme.toml` с координатами, шрифтами и цветами. Ось X направлена вправо, Y — вниз. После изменения текста или координат цифр достаточно повторить рендер. Шрифты и лицензия лежат в [fonts](fonts).

Если изменили саму сцену, сначала пересоберите фон, затем запустите `render.py`.

| Тема | Как пересобрать фон |
| --- | --- |
| [Beavers](themes/beavers/theme.toml) | После изменения слоёв мельницы или их положения запустите `python tools/make_beavers.py`. |
| [Launch Loop](themes/launch-loop/theme.toml) | После замены листа состояний ракеты запустите `python tools/make_vehicle_states.py`, затем `python tools/make_launch_loop.py`. |
| [Orbital Ops](themes/orbital/theme.toml) и [Silicon Lab](themes/silicon/theme.toml) | `python tools/make_themes.py` пересобирает оба фона за один запуск. |
| [Power Trio](themes/power-trio/theme.toml) | `python tools/make_power_trio.py` собирает сцену из [слоёв](themes/power-trio/layers). Порядок, координаты, ширина и число кадров заданы в [layout.json](themes/power-trio/layers/layout.json). Флаг `--redraw` перерисует исходные слои и заменит ручные правки. |
