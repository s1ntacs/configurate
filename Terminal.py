import sys, socket,os,argparse
from PyQt6.QtWidgets import QApplication,QVBoxLayout, QLabel, QLineEdit, QMainWindow, QPushButton, QWidget

HHH = []

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle(f"Эмулятор - [{os.getlogin()}@{socket.getfqdn()}]")

        self.label = QLabel()
        self.input = QLineEdit()
        

        button = QPushButton("Execute!")
        button.setCheckable(True)
        button.clicked.connect(self.execute_button)
        

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.input)
        layout.addWidget(button)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def execute_button(self):
        self.execute_command(self.input.text())

    def execute_command(self, command):
        command_list = parser(command)
        _his = history(command_list)
        match command_list[0]:
            case "cd":
                
                _his = history(command_list)
                self.label.setText("\n".join(_his[0:]))
                
            case "ls":
               
                _his = history(command_list)
                self.label.setText("\n".join(_his[0:]))
                
            case "exit":
                sys.exit()
            case _:
                print("Unavaliable command")




parsers = argparse.ArgumentParser()
parsers.add_argument("VFS", help = "Show VFS")
parsers.add_argument("-S",type=str, help = "Show StartScript")
args = parsers.parse_args()
with open(args.S,'r') as f:
    reading=f.readlines()
#if args.Output:
print(f"Working space {args.VFS} {args.S}{reading}")        


  
    

def parser(text):
    textarr = text.split(' ')
    return textarr

def history(text_his):
    global HHH
    HHH.append(" ".join(text_his))
    return HHH

app = QApplication(sys.argv)

window = MainWindow()
for i in reading:
    window.execute_command(i.strip('\n'))
    
window.show()

app.exec ()