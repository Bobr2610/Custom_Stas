# Custom Stats

<p align="center">
  <a href="https://github.com/Bobr2610"><strong>Профиль @Bobr2610 ↗</strong></a> · Сейчас выбрана тема <strong>Power Trio</strong>
</p>
<p align="center">
  <a href="https://github.com/Bobr2610">
    <img src="examples/power-trio/counter.gif" width="644" alt="Power Trio в действии — статистика Bobr2610 на барабане и гитарах">
  </a>
</p>

Генератор анимированных счётчиков для профиля GitHub. Один скрипт собирает **GIF и PNG** в разных стилях. Можно загрузить статистику по логину или подставить свои числа для проверки макета.

[Галерея](#галерея) · [Быстрый старт](#быстрый-старт) · [Добавление в профиль](#добавление-в-профиль) · [Автообновление](#автообновление) · [Настройка тем](#настройка-тем)

## Галерея

Нажмите на картинку, чтобы открыть анимацию.

| Превью | Тема и команда | Обновление |
| --- | --- | --- |
| [<img src="examples/beavers/counter.png" width="320" alt="Бобры, водопад и мельничное колесо">](examples/beavers/counter.gif) | **[Beavers](themes/beavers)**<br>Серия в центре мельничного колеса, остальные числа на деревянных табличках.<br>`--theme beavers` | Пример |
| [<img src="examples/launch-loop/counter.png" width="320" alt="Ракета и панель телеметрии">](examples/launch-loop/counter.gif) | **[Launch Loop](themes/launch-loop)**<br>Ракета взлетает и возвращается на площадку. Все три показателя видны с первого кадра и остаются на экране весь полёт.<br>`--theme launch-loop` | Пример |
| [<img src="examples/power-trio/counter.png" width="320" alt="Музыканты за студийным стеклом">](examples/power-trio/counter.gif) | **[Power Trio](themes/power-trio)**<br>На барабане — число вкладов, на гитарах — текущая и рекордная серии.<br>`--theme power-trio` | Ежедневно |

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
python render.py --theme beavers --theme launch-loop --theme power-trio --user Bobr2610 --output dist
```

### Проверка без сети

Вместо `--user` передайте три числа в порядке `TOTAL CURRENT LONGEST`. Например, эта команда покажет 1 284 вклада, текущую серию в 12 дней и рекорд в 37 дней.

```bash
python render.py --theme power-trio --values 1284 12 37 --output dist/power-trio
```

## Добавление в профиль

Для собственного обновляемого счётчика сделайте форк, включите Actions и запустите первую сборку в ветке `main`. Затем вставьте в README профиля ссылку на готовый файл в своём форке.

```html
<img src="https://raw.githubusercontent.com/USER/Custom_Stas/main/examples/power-trio/counter.gif" width="400" alt="Статистика GitHub">
```

Замените `USER` на свой логин, а `power-trio` — на имя активной темы из [theme.toml](theme.toml). Для статичной картинки замените `counter.gif` на `counter.png`. Если вы переименовали форк, измените и `Custom_Stas` в ссылке.

## Автообновление

[Build Custom Stats](.github/workflows/update-counter.yml) запускается по расписанию раз в сутки в **06:17 UTC**. Для ручного запуска откройте **Actions → Build Custom Stats → Run workflow** и выберите `main`.

Сборка обновляет **только тему из поля `active`** в корневом [theme.toml](theme.toml). После [проверки](tools/check_counters.py) GIF и PNG публикуются в `examples/<тема>/`, а копия PNG — в корне. Остальные примеры сохраняют прежние значения. При ошибке сборки остаётся последняя успешная публикация.

Чтобы сменить тему, измените `active`, запустите сборку и обновите ссылку на GIF в README профиля. Для публикации нужен доступ `contents: write`.

## Настройка тем

[render.py](render.py) накладывает статистику на готовые фоны. В каждой папке [themes](themes) есть свой `theme.toml` с координатами, шрифтами и цветами. Ось X направлена вправо, Y — вниз. После изменения текста или координат цифр достаточно повторить рендер. Шрифты и лицензия лежат в [fonts](fonts).

Если изменили саму сцену, сначала пересоберите фон, затем запустите `render.py`.

| Тема | Как пересобрать фон |
| --- | --- |
| [Beavers](themes/beavers/theme.toml) | После изменения слоёв мельницы или их положения запустите `python tools/make_beavers.py`. |
| [Launch Loop](themes/launch-loop/theme.toml) | После замены листа состояний ракеты запустите `python tools/make_vehicle_states.py`, затем `python tools/make_launch_loop.py`. |
| [Power Trio](themes/power-trio/theme.toml) | `python tools/make_power_trio.py` собирает сцену из [слоёв](themes/power-trio/layers). Флаг `--redraw` перерисует слои и заменит ручные правки. |
