# Makasarsky AI Studio

Загружайте материалы в ветку `main` через **Add file → Upload files** в подходящей папке. Для серии можно добавить подпапку с названием проекта.

| Папка | Материалы |
| --- | --- |
| [references](assets/references) | Референсы стиля, композиции и освещения |
| [characters](assets/characters) | Персонажи и ракурсы |
| [textures](assets/textures) | Текстуры и карты материалов |
| [backgrounds](assets/backgrounds) | Фоны и панорамы |
| [logos](assets/logos) | Логотипы и фирменная графика |
| [audio](assets/audio) | Музыка и звуки |

В новой задаче укажите нужные файлы или подпапку. [AGENTS.md](AGENTS.md) задаёт порядок подбора материалов. Сама загрузка файлов не запускает рендер.

[Сцены](scenes) · [Скрипты](scripts) · [Готовые ролики](renders)

## Закатная башня

[Скачать MP4](renders/tower/tower.mp4) · [Три превью](renders/tower)

![Закатная башня](renders/tower/preview-060.png)

Корневые ссылки generate.py и render.sh сохранены для совместимости с запуском в облачной среде.

В [scene.blend](scenes/tower/scene.blend) собраны процедурные материалы, 569 объектов и камера Orbit. Кадры 1–120 при 24 кадрах/с дают 5 секунд. Камера проходит дугу 52° с радиусом 26 единиц и снижается с 8,6 до 5. Вода и флаг статичны. Для тестового рендера выбраны Cycles CPU, 5 сэмплов и шумоподавление. На бликах возможен шум.

## Установка в Codex Cloud

Проверено на Linux x86_64 с лимитом в 4 CPU без GPU. Образ уже содержит Bash, curl, OpenSSL, zstd, coreutils, Blender 4.3.2 и FFmpeg с ffprobe 7.1.5. Генератор использует встроенный Python Blender. Пакеты pip не нужны.

Из каталога проекта выполните

```bash
cd /workspace/makasarsky-ai-studio
bash install.sh
export PATH=/workspace/bin:$PATH BAKU_RUNTIME_DIR=/tmp/baku
```

Скрипт рассчитан на указанный путь. Для нового расположения измените пути в install.sh и render.sh. Поскольку anoma.ly вернул HTTP 403, используется [релиз Baku 0.6.1](https://github.com/anomalyco/baku/releases/tag/v0.6.1) с GitHub. Нужен доступ к github.com и release-assets.githubusercontent.com. Скрипт проверяет SHA-256 установщика, официальный установщик проверяет подпись списка контрольных сумм и архив. Файлы находятся в /workspace/baku-runtime, команда ba в /workspace/bin. Повторный запуск использует готовую установку. Секреты и фоновый сервер не нужны.

Навык и справочники копируются из релиза в `.agents/skills/baku/` без замены локальных правок. При работе с агентом в проекте используйте $baku или откройте SKILL.md вручную. CLI подключён к встроенному Blender 5.3.0. Проверка при установке должна вернуть pong=true, затем exited=true. После перезапуска среды снова выполните export. Не рассчитывайте на сохранение сеансов.

## Воспроизведение

Выполните из каталога проекта в Bash. Для каждого прогона используйте пустой каталог, чтобы сохранить предыдущий результат.

```bash
project="$PWD"
mkdir -p "$project/build"
cd "$(mktemp -d "$project/build/take.XXXXXX")"
blender -b -t 4 --python-exit-code 1 -P "$project/scripts/generate.py"
blender -b scene.blend -t 4 --python-exit-code 1 -P "$project/scripts/verify.py"
bash "$project/scripts/render.sh"
cp frames/frame_0001.png preview-001.png
cp frames/frame_0060.png preview-060.png
cp frames/frame_0120.png preview-120.png
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_read_frames tower.mp4
```

Для рендера существующего исходника скопируйте `scenes/tower/scene.blend` в пустой каталог вместо запуска generate.py. Проверка verify.py проходит по всем 120 положениям камеры. Скрипт render.sh открывает файл в отдельном сеансе Baku, проверяет сцену, рендерит последовательность PNG и кодирует MP4. Сеанс закрывается при выходе. Ожидаются 640×360, 24/1, 5 секунд, 120 кадров.

Если Baku недоступен, после генерации в новом каталоге можно использовать стандартный Blender в фоновом режиме. Системный Blender 4.3.2 собран без OpenImageDenoise. Следующая команда отключает шумоподавление только для текущего запуска и повышает число сэмплов до 16. Проверены рендер кадра 60 и кодирование одного кадра.

```bash
mkdir -p frames
blender -b scene.blend -t 4 --python-expr 'import bpy; bpy.context.scene.cycles.use_denoising=False; bpy.context.scene.cycles.samples=16' -o "$PWD/frames/frame_####" -F PNG -a
ffmpeg -framerate 24 -start_number 1 -i frames/frame_%04d.png -frames:v 120 -c:v libx264 -pix_fmt yuv420p -crf 17 -movflags +faststart tower.mp4
```
