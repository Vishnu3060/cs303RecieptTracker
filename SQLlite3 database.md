
# SQLlite3 Database Documentation


## Schema Breakdown

PK = Primary Key
FK = Forign key

| Table Name   | Purpose                                        | Key Columns & Types |
| :---         | :---                                           | :---                |
| **`Stores`** | Stores merchant details where purchases occur. | `store_id` (PK, Auto-inc), `name` (TEXT), `address` (TEXT) |
| **`Receipts`** | Logs individual shopping trips linked to a store. | `receipt_id` (PK, Auto-inc), `store_id` (FK), `date` (INTEGER) |
| **`Products`** | Master catalog of general items tracked by the app. | `item_id` (PK), `Item_name` (TEXT, Unique), `Price` (INTEGER), `Qty` (INTEGER), `Category` (TEXT), `Notes` (TEXT) |
| **`Item_varients`** | Tracks specific sub-types or brands of a master product. | `varient_id` (PK), `item_id` (FK), `variety` (TEXT), `organic` (INTEGER) |
| **`Receipt_item`** | Junction table linking specific purchased items to a receipt. | `receipt_id` (FK), `item_id` (FK), `varient_id` (FK), `name` (TEXT), `price` (INTEGER), `quanity` (INTEGER), `quality` (INTEGER) |

## Database relational diagram
```
  Reciept_item -> Receipts -> Stores
  |         \
 \/         \/
Products -> Varients
```

## Data Conventions & Notes for Contributors
* **Currency (`Price` / `price`):** Stored as `INTEGER` (e.g., in cents) to avoid floating-point rounding errors. The PyQt6 UI converts these values to decimal format for display.
* **Dates (`date`):** Stored as `INTEGER` (in`DDMMYYYY` format integers)
* **Booleans (`organic`):** `0` represents `False` and `1` represents `True`.
* **Column Naming:** Note the exact spelling used in SQL queries (`Item_varients`, `varient_id`, and `quanity` in `Receipt_item`)

## Optional management tools to manange the database
DB browser for SQLlite

URL: https://sqlitebrowser.org/


Brief installation directions for DB browser for SQLlite (this program is NOT required for using the main Recieptradar program)
1. go to the downloads page: https://sqlitebrowser.org/dl/
2. choose the version for your OS
    ``` 
    Windows: choose either the portable zip or the installer (for installer double click on the exe and install it following the installation wizard, for portable find the exe containing the portable program and open it after extracting the zip to the desired location)

    MacOS: choose the MacOS option and open the dmg and drag the program into your applications folder and allow it in your security settings.

    Linux: For portable use the appimage version by installing libfuse3 to your distribution, then make it executable using "chmod +x appfile.appimage" (or right click > properties > enable Execute as Program if using the GNOME desktop enviorment) where appfile.appimage is the appimage to set executable. Then run it by locating it in the terminal "/path/appfile.appimage" (double click on it if using GNOME). For full installation follow the directions for your linux distribution on the download page or use the Flatpak version provided in your linux appstore. For example on Fedora install using dnf: sudo dnf install sqlitebrowser
    ```
