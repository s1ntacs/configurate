import sys, socket, os, argparse
from PyQt6.QtWidgets import QApplication, QVBoxLayout, QLabel, QLineEdit, QMainWindow, QPushButton, QWidget
import xml.etree.ElementTree as ET
import hashlib
import base64


class VFS:
    def __init__(self, xml_path):
        self.xml_path = xml_path
        self.name = None
        self.structure = {}
        self._load_vfs()

    def _load_vfs(self):
        try:
            tree = ET.parse(self.xml_path)
            root = tree.getroot()
            self.name = root.attrib.get('name', 'VFS')
            self.structure = self._parse_node(root)
        except Exception as e:
            print(f"Ошибка загрузки VFS: {e}")
            self.name = None
            self.structure = {}

    def _parse_node(self, node):
        result = {}
        for child in node:
            if child.tag == 'folder':
                result[child.attrib['name']] = self._parse_node(child)
            elif child.tag == 'file':
                # Декодируем base64 если есть атрибут encoding
                if child.attrib.get('encoding') == 'base64':
                    content = base64.b64decode(child.text).decode('utf-8') if child.text else ''
                else:
                    content = child.text or ''
                result[child.attrib['name']] = content
        return result

    def get_sha256(self):
        try:
            with open(self.xml_path, 'rb') as f:
                data = f.read()
            return hashlib.sha256(data).hexdigest()
        except Exception as e:
            print(f"Ошибка вычисления хеша: {e}")
            return None


class MainWindow(QMainWindow):
    def __init__(self, vfs, script_lines=None):
        super().__init__()
        self.vfs = vfs
        self.current_path = []
        self.history = []
        self.script_lines = script_lines or []
        self.script_index = 0

        self.setWindowTitle(f"Эмулятор - [{os.getlogin()}@{socket.gethostname()}]")

        self.label = QLabel()
        self.input = QLineEdit()

        button = QPushButton("Execute!")
        button.clicked.connect(self.execute_button)

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.input)
        layout.addWidget(button)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.input.returnPressed.connect(self.execute_button)

        if self.script_lines:
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(100, self.execute_script)

    def execute_script(self):
        """Выполняет команды из скрипта"""
        if self.script_index < len(self.script_lines):
            command = self.script_lines[self.script_index].strip()
            if command:
                self.input.setText(command)
                self.execute_command(command)

            self.script_index += 1

            from PyQt6.QtCore import QTimer
            QTimer.singleShot(500, self.execute_script)

    def execute_button(self):
        self.execute_command(self.input.text())
        self.input.clear()

    def _get_current_node(self):
        node = self.vfs.structure
        for folder in self.current_path:
            node = node.get(folder, {})
        return node

    def execute_command(self, command):
        command = command.strip()
        if not command:
            return

        self.history.append(command)

        command_list = self.parser(command)
        match command_list[0]:
            case "cd":
                if len(command_list) > 1:
                    path = command_list[1]

                    # Обработка специальных путей
                    if path == "..":
                        if self.current_path:
                            self.current_path.pop()
                            self.label.setText("Перешли на уровень выше")
                        else:
                            self.label.setText("Уже в корневой папке")
                        return
                    elif path == ".":
                        self.label.setText("Остались в текущей папке")
                        return
                    elif path.startswith("/"):
                        # Абсолютный путь - сбрасываем к корню
                        self.current_path = []
                        path = path[1:]
                        if not path:  # Если путь был просто "/"
                            self.label.setText("Перешли в корень VFS")
                            return

                    # Разбиваем сложные пути
                    folders = path.split('/')
                    node = self._get_current_node()

                    for folder in folders:
                        if folder and folder != ".":  # Пропускаем пустые и текущую папку
                            if folder == "..":
                                if self.current_path:
                                    self.current_path.pop()
                                node = self._get_current_node()
                            elif folder in node and isinstance(node[folder], dict):
                                self.current_path.append(folder)
                                node = node[folder]
                            else:
                                self.label.setText(f"Папка не найдена: {folder}")
                                return

                    self.label.setText(f"Перешли в папку: {'/'.join(self.current_path) or 'корень'}")
                else:
                    self.current_path = []
                    self.label.setText("Перешли в корень VFS")
            case "ls":
                node = self._get_current_node()
                if not node:
                    self.label.setText("Папка пуста")
                    return

                items = []
                for name, content in node.items():
                    if isinstance(content, dict):
                        items.append(f" {name}")
                    else:
                        items.append(f"{name}")

                self.label.setText("Содержимое:\n" + "\n".join(items))
            case "pwd":
                path = "/" + "/".join(self.current_path)
                self.label.setText(f"Текущий путь: {path}")

            case "history":
                if self.history:
                    history_text = "\n".join([f"{i + 1}. {cmd}" for i, cmd in enumerate(self.history[-10:])])
                    self.label.setText(f"Последние команды:\n{history_text}")
                else:
                    self.label.setText("История команд пуста")
            case "vfs-info":
                sha_hash = self.vfs.get_sha256()
                file_count, folder_count = self._count_vfs_items(self.vfs.structure)
                info = (f"VFS name: {self.vfs.name}\n"
                        f"SHA-256: {sha_hash}\n"
                        f"Файлов: {file_count}, Папок: {folder_count}\n"
                        f"Размер VFS: {self._get_vfs_size()} байт")
                self.label.setText(info)
            case "back":  # НОВАЯ КОМАНДА
                self.current_path = []  # Сбрасываем путь к корню
                self.label.setText("Вернулись в начало работы")

            case "exit":
                sys.exit()
            case _:
                self.label.setText(f"Unavailable command: {command_list[0]}")

    def _count_vfs_items(self, node):
        """Рекурсивно подсчитывает файлы и папки в VFS"""
        files = 0
        folders = 0
        for name, content in node.items():
            if isinstance(content, dict):
                folders += 1
                sub_files, sub_folders = self._count_vfs_items(content)
                files += sub_files
                folders += sub_folders
            else:
                files += 1
        return files, folders

    def _get_vfs_size(self):
        """Вычисляет общий размер данных в VFS"""

        def calc_size(node):
            size = 0
            for name, content in node.items():
                if isinstance(content, dict):
                    size += calc_size(content)
                else:
                    size += len(content.encode('utf-8'))
            return size

        return calc_size(self.vfs.structure)

    def parser(self, text):
        textarr = text.split(' ')
        return textarr


def load_script(script_path):
    """Загружает скрипт из файла"""
    try:
        with open(script_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        return [line.strip() for line in lines if line.strip()]
    except Exception as e:
        print(f"Ошибка загрузки скрипта: {e}")
        return []


if __name__ == "__main__":
    parser_arg = argparse.ArgumentParser(description="Эмулятор терминала с VFS")
    parser_arg.add_argument("vfs_file", help="Путь к файлу VFS (.xml)")
    parser_arg.add_argument("-S", "--script", help="Путь к стартовому скрипту")

    args = parser_arg.parse_args()

    print(f"Параметры запуска:")
    print(f"  VFS файл: {args.vfs_file}")
    print(f"  Скрипт: {args.script}")

    vfs = VFS(args.vfs_file)

    script_lines = []
    if args.script:
        script_lines = load_script(args.script)
        print(f"Загружено команд из скрипта: {len(script_lines)}")

    app = QApplication(sys.argv)
    window = MainWindow(vfs, script_lines)
    window.show()

    sys.exit(app.exec())