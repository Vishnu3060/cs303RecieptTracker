# pyqt6 User Interface with SQLlite3 database management for cs303 Recieptradar
#
# This program uses PyQt6 and Qt6 designer ui files containing the UI design layouts and includes 
# tools to manage the database within the UI including adding items, editing items, and uploading 
# a reciept image to send to the openCV C++ based image recognition to process into the database
# requires main.ui, items.ui, and camera.ui and installing pyqt6 by running "pip install pyqt6"
# Author Joey Staebler

import sys
import subprocess
import os

from PyQt6 import QtWidgets
from PyQt6.QtWidgets import QApplication, QDialogButtonBox, QWidget, QLineEdit, QPushButton, QTextEdit, QVBoxLayout, QMainWindow, QDialog, QMessageBox, QTableWidgetItem
#from PyQt6.QtGui import QIcon, QAction
from PyQt6 import uic
import sqlite3

# global variables
DATABASE_PATH = "../ReceiptRadarDatabasetemp.db"
OPENCV_PATH = "../openCVTesting/build/openCVExec"

# @brief MainWindow Class: An instance of the main window of the UI with main actions that connect the entire UI program
class MainWindow(QMainWindow):
    # main default constructor
    def __init__(self):
        super().__init__()

        # fetch main window UI and set its window title
        uic.loadUi('main.ui', self)
        self.setWindowTitle("Reciept Radar")

        # button actions
        self.quitButton.clicked.connect(self.quit)
        self.uploadButton.clicked.connect(self.openUpload)
        self.scanButton.clicked.connect(self.openScanner)
        self.listButton.clicked.connect(self.openItems)
        self.receiptsButton.clicked.connect(self.openRecieptsWindow)
        self.actionAdd.triggered.connect(self.openAdd)
        self.actionUpload.triggered.connect(self.openUpload)
        self.actionItems.triggered.connect(self.openItems)
        self.actionReciepts.triggered.connect(self.openRecieptsWindow)
        self.actionQuit.triggered.connect(self.quit)

    # pressed quit button action
    def quit(self):
        sys.exit()

    # pressed scan button action
    def openScanner(self):
        self.scanWindow = CameraDialog()
        self.scanWindow.show()

    # pressed upload button action
    def openUpload(self):
        self.uploadWindow = UploadDialog()
        self.uploadWindow.show()

    # pressed item list button action
    def openItems(self):
        self.itemWindow = ItemDialog()
        self.itemWindow.show()

    # pressed My Reciepts button action
    def openRecieptsWindow(self):
        self.recieptsWindow = MyReceipts()
        self.recieptsWindow.show()


    def openAdd(self):
        self.addWindow = AddItem()
        self.addWindow.show()


# @brief AddItem Class: instance of an add item window that allows the user to add a missing item to the database and adds that item when the user presses OK
class AddItem(QWidget):
    def __init__(self):
        super().__init__()

        # fetch Additem window ui and set title
        uic.loadUi("additem.ui", self)
        self.setWindowTitle("Add Missing Item")

        # button actions
        ok_button = self.buttonBox.button(QDialogButtonBox.StandardButton.Ok)
        cancel_button = self.buttonBox.button(QDialogButtonBox.StandardButton.Cancel)
        ok_button.clicked.connect(self.on_ok)
        cancel_button.clicked.connect(self.on_cancel)

    # OK button action
    def on_ok(self):
        # custom varibles for each field in the UI for the item information
        name = self.text_item_name.toPlainText().strip().lower()
        price = int(self.text_price.toPlainText().strip())
        qty = int(self.text_qty.toPlainText().strip())
        category = self.text_category.toPlainText().strip()
        notes = self.text_notes.toPlainText()
        receipt_id = int(self.receipt_id.toPlainText().strip())

        # link to database and make a cursor
        database_connection = sqlite3.connect(DATABASE_PATH)
        cur = database_connection.cursor()

        # insert the new item into the list of products
        product_query = """
            INSERT INTO Products (Item_name, Price, Qty, Category, Notes) 
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT (Item_name) DO UPDATE SET Qty = Qty + excluded.Qty
        """
        cur.execute(product_query, (name, price, qty, category, notes))


        # search for item ID from item name in the Products table
        cur.execute("SELECT item_id FROM Products WHERE Item_name = ?", (name,))
        row = cur.fetchone()
        item_id = row[0] if row else None

        # Check if this item is already on this receipt
        cur.execute("SELECT quanity FROM Receipt_item WHERE receipt_id = ? AND item_id = ?", (receipt_id, item_id))
        existing_item = cur.fetchone()

        # if that item exists then just update quanity otherwise insert it in a new row of the Receipt_item table
        if existing_item:
            cur.execute("UPDATE Receipt_item SET quanity = quanity + ? WHERE receipt_id = ? AND item_id = ?",(qty, receipt_id, item_id))
        else:
            cur.execute("INSERT INTO Receipt_item (receipt_id, item_id, name, price, quanity) VALUES (?, ?, ?, ?, ?)", (receipt_id, item_id, name, price, qty))

        # commit changes, close database, and close window
        database_connection.commit()
        database_connection.close()
        self.close()

    def on_cancel(self):
        self.close()

    

# @brief ItemDialog Class: instance of an item window that displays all the items in the database and also has actions to edit or add items
class ItemDialog(QWidget):
    def __init__(self):
        super().__init__()

        # fetch item UI and set window title
        uic.loadUi('items.ui', self)
        self.setWindowTitle("My Items")

        # load database and make cursor
        database_connection = sqlite3.connect(DATABASE_PATH)
        cur = database_connection.cursor()

        # get number of rows and ensure there are enough columns (if not force add missing columns)
        cur.execute("SELECT COUNT(*) FROM Products")
        row_count = cur.fetchone()[0] # get row count using fetchone() tuple (row,)
        self.tableWidget.setRowCount(row_count)
        self.tableWidget.setColumnCount(5)

        query = """
        SELECT
            Products.item_id,
            Products.Item_name,
            Products.Price,
            Products.Qty,
            Products.Category
        FROM Products
        """

        # load table widget from SQLlite database
        table_row = 0
        for row in cur.execute(query):
            self.tableWidget.setItem(table_row, 0, QtWidgets.QTableWidgetItem(str(row[0])))
            self.tableWidget.setItem(table_row, 1, QtWidgets.QTableWidgetItem(str(row[1])))
            self.tableWidget.setItem(table_row, 2, QtWidgets.QTableWidgetItem(str(row[2])))
            self.tableWidget.setItem(table_row, 3, QtWidgets.QTableWidgetItem(str(row[3])))
            self.tableWidget.setItem(table_row, 4, QtWidgets.QTableWidgetItem(str(row[4])))
            table_row += 1

        # close database
        database_connection.close()


        # button actions
        self.backButton.clicked.connect(self.goBack)
        self.scanButton.clicked.connect(self.openScanner)
        self.addItemButton.clicked.connect(self.addItemAction)
        self.editButton.clicked.connect(self.editItemsAction)

    # pressed back button (for now close the window will imporve later)
    def goBack(self):
        self.close()

    # pressed scan button action: open a CameraDialog window (scanning)
    def openScanner(self):
        self.scanWindow = CameraDialog()
        self.scanWindow.show()

    # pressed add missing item: open an addItem window
    def addItemAction(self):
        self.addItemWindow = AddItem()
        self.addItemWindow.show()

    # pressed edit items: open an EditItem window
    def editItemsAction(self):
        self.editItemWindow = EditItem()
        self.editItemWindow.show()


# @brief EditItem Class: Instance of an edit item window that displays all items in an editable table and submits changes to the database upon OK
class EditItem(QWidget):
    def __init__(self):
        super().__init__()

        # fetch item UI and set window title
        uic.loadUi('edititems.ui', self)
        self.setWindowTitle("Edit items")

        # modified rows tracker set variable
        self.modified_rows = set()

        self.loadTable()

        # Connect the table's itemChanged signal AFTER loading data
        self.tableWidget.itemChanged.connect(self.trackChanges)

        # button actions
        ok_button = self.buttonBox.button(QDialogButtonBox.StandardButton.Ok)
        cancel_button = self.buttonBox.button(QDialogButtonBox.StandardButton.Cancel)
        ok_button.clicked.connect(self.onOK)
        cancel_button.clicked.connect(self.onCancel)


    # loadTable: loads table from SQLlite3 database of the items into the editable table
    def loadTable(self):
        # Block signals while populating so we don't log initial data as "edits"
        self.tableWidget.blockSignals(True)

        # load database
        database_connection = sqlite3.connect(DATABASE_PATH)
        cur = database_connection.cursor()

        # get number of rows and ensure there are enough columns (if not force add missing columns)
        cur.execute("SELECT COUNT(*) FROM Products")
        row_count = cur.fetchone()[0] # get row count using fetchone() tuple (row,)

        # set rows and columns of the table
        self.tableWidget.setRowCount(row_count)
        self.tableWidget.setColumnCount(5)

        query = """
        SELECT
            Products.item_id,
            Products.Item_name,
            Products.Price,
            Products.Qty,
            Products.Category
        FROM Products
        """

        # load table widget from SQLlite database
        table_row = 0
        for row in cur.execute(query):
            self.tableWidget.setItem(table_row, 0, QtWidgets.QTableWidgetItem(str(row[0])))
            self.tableWidget.setItem(table_row, 1, QtWidgets.QTableWidgetItem(str(row[1])))
            self.tableWidget.setItem(table_row, 2, QtWidgets.QTableWidgetItem(str(row[2])))
            self.tableWidget.setItem(table_row, 3, QtWidgets.QTableWidgetItem(str(row[3])))
            self.tableWidget.setItem(table_row, 4, QtWidgets.QTableWidgetItem(str(row[4])))
            table_row += 1

        # close database
        database_connection.close()

        # Re-enable signals now that loading is finished
        self.tableWidget.blockSignals(False)

    # trackChanges: Whenever any cell changes, add its row number to the modified rows set (unique rows only)
    def trackChanges(self, item):
        self.modified_rows.add(item.row())

    # makeChanges: commits all changes in the UI table to the SQLlite3 database
    def makeChanges(self):
        # Only connect to the database if the user actually changed something
        if not self.modified_rows:
            return

        # link database and make cursor
        database_connection = sqlite3.connect(DATABASE_PATH)
        cur = database_connection.cursor()

        update_query = """
        UPDATE Products
        SET Item_name = ?, Price = ?, Qty = ?, Category = ?
        WHERE item_id = ?
        """

        # commit all changes in every row that has been modified in the table
        for row in self.modified_rows:
            item_id = self.tableWidget.item(row, 0).text()
            item_name = self.tableWidget.item(row, 1).text()
            price = self.tableWidget.item(row, 2).text()
            qty = self.tableWidget.item(row, 3).text()
            category = self.tableWidget.item(row, 4).text()


            # submit a change to the database
            cur.execute(
                update_query, (item_name, price, qty, category, item_id)
            )


        # commit database changes and close it
        database_connection.commit()
        database_connection.close()


    def onOK(self):
        self.makeChanges()
        self.close()

    def onCancel(self):
        self.close()


# @brief MyReceipts: Window instance that lists all the tracked Reciepts in the database
class MyReceipts(QDialog):
    def __init__(self):
        super().__init__()

        # fetch camera UI and set window title
        uic.loadUi('myreceipts.ui', self)

        self.loadTable()

        # button actions
        self.back_button.clicked.connect(self.goBack)


    def loadTable(self):
        # load database and make cursor
        database_connection = sqlite3.connect(DATABASE_PATH)
        cur = database_connection.cursor()

        # get number of rows and ensure there are enough columns (if not force add missing columns)
        cur.execute("SELECT COUNT(*) FROM Receipts")
        row_count = cur.fetchone()[0] # get row count using fetchone() tuple (row,)
        self.receipt_table.setRowCount(row_count)
        self.receipt_table.setColumnCount(4)

        query = """
        SELECT
            Receipts.receipt_id,
            Receipts.date,
            Receipts.store_id,
            Stores.name,
            Stores.address
        FROM Receipts
        LEFT JOIN Stores ON Receipts.store_id = Stores.store_id
        """

        # load table widget from SQLlite database (ID, name, date, address)
        table_row = 0
        for row in cur.execute(query):
            self.receipt_table.setItem(table_row, 0, QtWidgets.QTableWidgetItem(str(row[0])))
            self.receipt_table.setItem(table_row, 1, QtWidgets.QTableWidgetItem(str(row[3])))

            # format date with padding
            date_str = str(row[1]).zfill(8)
            formatted_date = f"{date_str[2:4]}/{date_str[:2]}/{date_str[4:]}"

            self.receipt_table.setItem(table_row, 2, QtWidgets.QTableWidgetItem(formatted_date))
            self.receipt_table.setItem(table_row, 3, QtWidgets.QTableWidgetItem(str(row[4])))
            table_row += 1

        # close database
        database_connection.close()

    # pressed back button (for now close the window will imporve later)
    def goBack(self):
        self.close()


# @brief UploadDialog: instance of an Upload window to upload a reciept image to send to the reciept program
class UploadDialog(QWidget):
    def __init__(self):
        super().__init__()

        uic.loadUi('uploadimage.ui', self)

        self.ok_button = self.buttonBox.button(QDialogButtonBox.StandardButton.Ok)
        self.cancel_button = self.buttonBox.button(QDialogButtonBox.StandardButton.Cancel)

        # initalize selected file path to none and disable ok button
        self.selected_file = None
        self.ok_button.setEnabled(False)

        
        # button actions
        self.uploadButton.clicked.connect(self.uploadImage)
        self.ok_button.clicked.connect(self.onOK)
        self.cancel_button.clicked.connect(self.onCancel)

    @property
    def selected_file(self):
        return self._selected_file

    @selected_file.setter
    def selected_file(self, path):
        self._selected_file = path
        # Automatically enable OK if path is valid, disable if None/empty
        self.ok_button.setEnabled(bool(path))


    # uploadImage: opens file dialog then sets it as the file to use enables OK button after file path is set
    def uploadImage(self):
        file_path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self,
            "Select an Image",
            "",
            "Image Files (*.png *.jpg *.jpeg *.bmp *.gif)",
        )

        # if file path is set, set it as selected file property and display selected file path in the UI
        if file_path:
            self.selected_file = file_path
            self.imageLabel.setText(f"Selected: {file_path}")

    def onOK(self):
        full_file_path = os.path.abspath(self.selected_file)
        if self.selected_file:
            subprocess.Popen([OPENCV_PATH, full_file_path])
            self.close()

    def onCancel(self):
        self.close()



class CameraDialog(QDialog):
    def __init__(self):
        super().__init__()

        # fetch camera UI and set window title
        uic.loadUi('camera.ui', self)
        self.setWindowTitle("Scan Reciept")

        # button actions
        self.backButton.clicked.connect(self.goBack)

    # pressed back button (for now close the window will imporve later)
    def goBack(self):
        self.close()



if __name__ == '__main__':
    app = QApplication(sys.argv)

    # window instence
    window = MainWindow()
    window.show()

    app.exec()





# IGNORE FOR NOW (error handling and subprocess testing notes)
        # exe_path = "./a.out"

        # try:
        #     testprocess = subprocess.run([exe_path], capture_output=True, text=True)
        # except Exception as e:
        #     QMessageBox.critical(self,"Error",f"Executable not found or failed to launch {str(e)}")

        # teststdout = testprocess.stdout.strip()

        # msgBox = QMessageBox(self)
        # msgBox.setWindowTitle("Warning")
        # msgBox.setText(teststdout)
        # msgBox.exec()

        # # temp hello world c++ stdout communication test
        # exe_path = "./a.out"

        # try:
        #     testprocess = subprocess.Popen([exe_path], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        # except Exception as e:
        #     QMessageBox.critical(self,"Error",f"Executable not found or failed to launch {str(e)}")

        # teststdout = testprocess.stdout.strip()

        # msgBox = QMessageBox(self)
        # msgBox.setWindowTitle("Warning")
        # msgBox.setText(teststdout)
        # #msgBox.
        # msgBox.exec()