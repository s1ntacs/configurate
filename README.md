Эмулятор терминала с VFS - Этап 3

1. Общее описание
Эмулятор терминала с поддержкой виртуальной файловой системы (VFS), реализованный на Python с использованием PyQt6. Проект имитирует работу командной строки UNIX-подобной ОС с возможностью выполнения базовых команд и навигации по виртуальной файловой системе, загружаемой из XML-файла.

2. Описание функций и настроек
Основные компоненты:
Класс VFS
__init__(self, xml_path) - инициализация VFS из XML-файла

_load_vfs(self) - загрузка и парсинг XML-структуры

_parse_node(self, node) - рекурсивный парсинг узлов XML (поддержка base64)

get_sha256(self) - вычисление хеша SHA-256 VFS файла

Класс MainWindow
__init__(self, vfs, script_lines) - инициализация GUI и загрузка скрипта

execute_command(self, command) - обработка и выполнение команд

execute_script(self) - пошаговое выполнение команд из скрипта

_get_current_node(self) - получение текущего узла VFS

_count_vfs_items(self, node) - подсчет файлов и папок в VFS

_get_vfs_size(self) - вычисление общего размера VFS

Поддерживаемые команды:
ls - просмотр содержимого текущей директории VFS

cd <folder> - переход в указанную папку VFS

echo <text> - вывод текста

vfs-info - информация о загруженной VFS (имя, хеш, статистика)

pwd - вывод текущего пути в VFS

history - просмотр истории команд (последние 10)

back - возврат в корень VFS

exit - выход из эмулятора

Параметры командной строки:
vfs_file (обязательный) - путь к XML-файлу VFS

-S, --script (опциональный) - путь к стартовому скрипту

Запуск эмулятора:
# Базовый запуск
python Terminal.py vfs.xml

# Запуск со скриптом
python Terminal.py vfs.xml -S script.sh

# Отладочный режим (вывод параметров)
python Terminal.py vfs_minimal.xml -S test_script.sh

Тестирование различных VFS
# Минимальная VFS
python Terminal.py vfs_minimal.xml

# Многоуровневая VFS
python Terminal.py vfs_multilevel.xml -S test_vfs_multilevel.sh

# Тестирование ошибок
python Terminal.py vfs.xml -S test_vfs_errors.sh
