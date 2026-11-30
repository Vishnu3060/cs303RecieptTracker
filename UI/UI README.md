# Title: UI for Recieptradar
Collaborator: Joey Staebler
Github: https://github.com/Vishnu3060/cs303RecieptTracker

## Description

This program uses PyQt6 and Qt6 designer ui files containing the UI design layouts and includes tools to manage the database within the UI including adding items, editing items, and uploading a reciept image to send to the openCV C++ based image recognition to process into the database.

## Dependances

sqlite3

Pyqt6: QtWidgets, QApplication, QDialogButtonBox, QWidget, QLineEdit, QPushButton, QTextEdit, QVBoxLayout, QMainWindow, QDialog, QMessageBox, QTableWidgetItem, uic


# Program structure (subject to change for now)

project-root/
├── UI/
│   ├── ui.py
│   ├── main.ui
│   ├── camera.ui
│   ├── edititems.ui
│   ├── myreceipts.ui
│   ├── itemui
│   └── additem.ui
├── backend/
│   └── receipt_scanner.cpp
└── database/
    └── items.db

## How to execute the User Interface

1. install python 3.12.13 or newer
2. install pyqt6 by running pip: "pip install pyqt6"
3. run the python script in a folder with all the .ui files included in the same folder (change directory locations to match your system): /usr/bin/python "/home/name/folder/ui.py"

## Usage
/usr/bin/python "path/to/project/UI/ui.py"