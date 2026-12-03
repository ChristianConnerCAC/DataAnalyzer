import tkinter as kin
from tkinter import ttk as t
from tkinter import filedialog

import csv
import windowPosition
import time
import guidance
import copy

# Sort allows the ascending and descending of the table.
import sort
# Search allows the search bar, buttons and search table to work.
import search
# TVnavi is for navigation like buttons
import TVnavi
# Command Bar Rules
import command
import GV

# Microservices
import compareMicroservice
import symbolMicroservice
import communications
import noteMicroservice
#Rearrange to look nicer later
#Displays the second screen called "Table View"
#Geometry matches with DA.py
#CSV connected
def tableView(tableStored, limiterRows, limiterColumns):
    tableDisplay = kin.Tk()
    tableDisplay.title("Table View")
    tableDisplay.geometry("1000x600")

    # Creates another window to fix an issue I couldn't solve.
    csvDisplay = kin.Toplevel(tableDisplay)
    csvDisplay.title("CSV Table")
    csvDisplay.geometry("900x600")

    # The location of the grids for CSV and in Table
    positionGrid = windowPosition.createGrid(csvDisplay, csvDisplay)
    positionGrid.pack(side="bottom", pady=5)

    positionGrid = windowPosition.createGrid(tableDisplay, tableDisplay)
    positionGrid.pack(side="bottom", anchor="e", padx=10, pady=5)

     # Holds the table in its own section
    tableWhole = kin.Frame(csvDisplay)
    tableWhole.pack(anchor="w", pady=(50, 0))

    tableColrow = t.Treeview(tableWhole, show="tree headings", height=10)
    tableColrow.pack(anchor="nw")

    noteFrame = kin.Frame(tableWhole)
    noteFrame.pack(anchor="w", pady=5)

    notesText = kin.Text(noteFrame, width=50, height=5)
    notesText.pack(side="left", padx=5)

    notesText.pack_forget()

    def toggleNotes():
        # Does a check if notes are displayed.
        # Hides the buttons
        if notesText.winfo_ismapped():
            notesText.pack_forget()
            saveButton.pack_forget()
        else:
            # If saved note gets it.
            savedNote = noteMicroservice.sendNote("data", "DataAnalyzer", "")
            
            # Gets the note box and loads saved.
            notesText.pack(side="left", padx=5)
            notesText.delete("1.0", "end")
            notesText.insert("1.0", savedNote)
            saveButton.pack(side="left", padx=5)

    notesButton = kin.Button(noteFrame, text="Notes", command=toggleNotes)
    notesButton.pack(side="left", padx=5)

    def saveNote():
        currentNote = notesText.get("1.0", "end-1c")
        noteMicroservice.sendNote("data", "DataAnalyzer", currentNote)

    saveButton = kin.Button(noteFrame, text="Save Note", command=saveNote)
    saveButton.pack(side="left", padx=5)
    saveButton.pack_forget()

    statsFrame = kin.Frame(tableWhole)
    statsFrame.pack(anchor="w", pady=5)

    # Small Microservice labels
    meanLabel = kin.Label(statsFrame, text="Mean: ")
    meanLabel.pack(side="left", padx=5)

    # Label for median
    medianLabel = kin.Label(statsFrame, text="Median: ")
    medianLabel.pack(side="left", padx=5)

    # Label for mode
    modeLabel = kin.Label(statsFrame, text="Mode: ")
    modeLabel.pack(side="left", padx=5)

    # Label for min
    minLabel = kin.Label(statsFrame, text="Min: ")
    minLabel.pack(side="left", padx=5)

    # Label for max
    maxLabel = kin.Label(statsFrame, text="Max: ")
    maxLabel.pack(side="left", padx=5)

    # Label for Uniques
    uniqueLabel = kin.Label(statsFrame, text="Unique: ")
    uniqueLabel.pack(side="left", padx=5)

    statsEntry = kin.Entry(statsFrame, width=5)
    statsEntry.pack(side="left", padx=5)

    def confirmStats():
        # Grabs the row number that is entered.
        # Then does a valid row check.
        rowNumber = int(statsEntry.get())
        if rowNumber < 1 or rowNumber > len(rowStarters):
            return

        #Sends the information to the Statistics Microservice.
        selected = communications.communicationsOut(rowStarters[rowNumber - 1])

        # Refreshes the contents and calculations.
        meanLabel.config(text=f"Mean: {selected['mean']}")
        medianLabel.config(text=f"Median: {selected['median']}")
        modeLabel.config(text=f"Mode: {selected['mode']}")
        minLabel.config(text=f"Min: {selected['min']}")
        maxLabel.config(text=f"Max: {selected['max']}")
        uniqueLabel.config(text=f"Unique: {selected['unique']}")

    statsButton = kin.Button(statsFrame, text="Confirm", command=confirmStats)
    statsButton.pack(side="left", padx=5)


    #Symbol Reformatter Microservice control
    symbolFrame = kin.Frame(tableWhole)
    symbolFrame.pack(anchor="e", pady=5)

    # Confirms the symbol being used on a row or column.
    def confirmSymbol():
        nonlocal colHeaders, rowStarters

        # Row and Column and the symbol
        rowCol = rowColEntry.get()
        symbol = symbolDropdown.get()

        # Test to make sure its getting the right symbol
        # Debugging
        print("Confirm:", symbol)

        tableData = [colHeaders] + rowStarters

        # Sends the information to the microservice.
        newTable = symbolMicroservice.reformatTables(tableData,rowCol,symbol)

        # Refreshes the contents of the table to match.
        colHeaders = newTable[0]
        rowStarters = newTable[1:]
        refreshContents()

    # Checks if the microservice is running.
    if symbolMicroservice.checkMicroservice():

        # Allows entry for row or columns.
        rowColEntry = kin.Entry(symbolFrame, width=9)
        rowColEntry.pack(side="left", padx=6)

        # Locks symbol drop down
        symbolDropdown = t.Combobox(symbolFrame, values=["$", "%"], width=5, state="readonly")
        symbolDropdown.current(0)
        symbolDropdown.pack(side="left", padx=5)

        symbolButton = kin.Button(symbolFrame, text="Confirm Application", command=confirmSymbol)
        symbolButton.pack(side="left", padx=5)


    # These help store for the Comparison Microservice.
    compareMode = False
    oldData = None
    oldDisplay = None
    oldTableColrow = None

    # Turning comparison mode on and off
    # For the Comparison Microservice.
    def toggleCompare():
        nonlocal compareMode, oldData, oldDisplay, oldTableColrow

        if compareMode == False:
            compareMode = True

            # Makes a copy of the original table before the changes.
            if oldData == None:
                oldData = copy.deepcopy([colHeaders] + rowStarters)

            # Changes the button to green.
            compareButton.config(bg="green")

            # Separate display for the original table.
            oldDisplay = kin.Toplevel(tableDisplay)
            oldDisplay.title("Original CSV Table")
            oldDisplay.geometry("800x400")

            # This allows it to track the current position of the table.
            # Then places it on the left of the current table.
            csvDisplay.update_idletasks()

            currentX = csvDisplay.winfo_x()
            currentY = csvDisplay.winfo_y()

            # Creates the Treeview 
            # Sets up the row number column
            oldDisplay.geometry(f"800x400+{currentX - 800}+{currentY}")

            oldTableColrow = t.Treeview(oldDisplay, show="tree headings", height=10)
            oldTableColrow.pack(anchor="nw", pady=(50,0))

            oldTableColrow.heading("#0", text="")
            oldTableColrow.column("#0", width=40, stretch=False)

            oldTableColrow["columns"] = list(range(len(oldData[0])))

            columnNumber = 0
            for each in oldData[0]:
                oldTableColrow.heading(columnNumber, text=each)
                oldTableColrow.column(columnNumber, width=75)
                columnNumber = columnNumber + 1

            rowNumber = 1
            for each in oldData[1:]:
                oldTableColrow.insert("", "end", text=rowNumber, values=each)
                rowNumber = rowNumber + 1
            refreshContents()

        else:
            # When turned off,
            # Comparison Mode.
            compareMode = False
            refreshContents()

            # Changes the button back to original color.
            compareButton.config(bg="SystemButtonFace")

            # Closes the original table window.
            if oldDisplay:
                oldDisplay.destroy()
                oldDisplay = None
                oldTableColrow = None

    # Checks if the comparison microservice is running
    # Then adds it below the table.
    if compareMicroservice.checkMicroservice():
        compareButton = kin.Button(tableWhole, text="", width=3, height=1, command=toggleCompare)
        compareButton.pack(side="left", pady=5)

        compareText = kin.Label(tableWhole, text="Compare")
        compareText.pack(side="left", padx=5)
    
    # Adds for Editing
    # The row number column + width
    tableColrow.heading("#0", text="")
    tableColrow.column("#0", width=40, stretch=False)

    # Allows for editing a cell by double click.
    def cellEdit(editEvent):
        # For finding the row and column
        selectedRow = tableColrow.identify_row(editEvent.y)
        selectedColumn = tableColrow.identify_column(editEvent.x)

        # Return nothing if no row is selected
        # Prevents editing frmo row number column.
        if selectedRow == "":
            return
        if selectedColumn == "#0":
            return

        # Abides by the set and pages
        # registering where the current set and page is for editing.

        rowNumber = tableColrow.index(selectedRow) + (firPage * limiterRows)
        columnNumber = int(selectedColumn.replace("#", "")) - 1 + firColumn
        clickedValue = rowStarters[rowNumber][columnNumber]
        cellPosition = tableColrow.bbox(selectedRow, selectedColumn)

        # Accounting if the cell has no position.
        if not cellPosition:
            return

        # Entry Box 
        x,y, width, height = cellPosition

        # Entry Box to the cell that is selected.
        editBox = kin.Entry(tableColrow)
        editBox.place(x=x, y=y, width=width, height=height)

        # Inserts current cell value
        editBox.insert(0, clickedValue)
        # .focus allows to type.
        editBox.focus()

        # This allows to refresh the page.
        # Keeping all contents that were edited.
        # Updating the main table.
        # Removing the editing box.
        def saveEdit(editEvent):
            newVal = editBox.get()
            rowStarters[rowNumber][columnNumber] = newVal
            editBox.destroy()
            refreshContents()
        editBox.bind("<Return>", saveEdit)
        print (rowNumber, columnNumber)

    # Double Click Bind from Tkinter.
    tableColrow.bind("<Double-1>", cellEdit)

    # This holds buttons for the command screen
    infoSection = kin.Frame(tableDisplay)
    infoSection.pack(fill="both", expand=True , padx=6, pady=6)

    # Command Box to type in for commands
    infoBox = kin.Text(infoSection, bg="white", height=20, width=110)
    infoBox.pack()

    # Holds search bar as their own section
    searchHold =kin.Frame(infoSection)
    searchHold.pack(anchor="w", pady=6)

    # Search Bar to find information
    searchSelection = kin.Entry(searchHold, width= 50)
    searchSelection.pack(side="left")

    # Holds Buttons as their own section.
    buttonHold = kin.Frame(infoSection)
    buttonHold.pack(side="left", anchor="n", pady=10)

    setHold = kin.Frame(buttonHold)
    setHold.pack(side="left", padx=5)

    pageHold = kin.Frame(buttonHold)
    pageHold.pack(side="left", padx=5)

    # Allows for the export as .csv for the new
    # drop down as one of the selections
    def exportCSV():
        filePath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not filePath:
            return

        with open(filePath, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(colHeaders)
            writer.writerows(rowStarters)

    # Displays the pop up window for the export options.
    def exportWindow():
        exportDisplay = kin.Toplevel(tableDisplay)
        exportDisplay.title("Export")
        exportDisplay.geometry("400x300")

        exportOptions = kin.StringVar()
        exportOptions.set("Export Only Table as .csv")

        exportMenu = kin.OptionMenu(exportDisplay, exportOptions, "Export Only Table as .csv", command=lambda selected: exportCSV())
        exportMenu.pack(fill="x", padx=20, pady=15)

    # For the pop up and selection for the graph
    # Line Graph is to set everything up then ill work on the rest for variety.
    def graphWindow():
        graphDisplay = kin.Toplevel(tableDisplay)
        graphDisplay.title("Graph")
        graphDisplay.geometry("400x300")

        graphOptions = kin.StringVar()
        graphOptions.set("Select Graph Type")

        def graphSelected(selected):
            if selected == "Line Graph":
                GV.graphView(tableDisplay, rowStarters, colHeaders)
                graphDisplay.destroy()

        graphMenu = kin.OptionMenu(graphDisplay, graphOptions, "Bar Graph", "Line Graph", "Pie Chart", command=graphSelected)
        graphMenu.pack(fill="x", padx=20, pady=15)

    # Graph Button that allows the user to choose a graph.
    graphButton = kin.Button(infoSection, text="Graph", command=graphWindow, font=("Courier New", 20), width=10)
    graphButton.pack(side="left", anchor="w")

    # Allows the user to export into a CSV, etc..
    exportButton = kin.Button(infoSection, text="Export", command=exportWindow, font=("Courier New", 20), width=10)
    exportButton.pack(side="left", anchor="e")

    # This sees if we have the CSV data.
    # Grabs data for rows and columns.
    # A row needs to appear first.
    if tableStored:
        colHeaders = tableStored[0]
        rowStarters = tableStored[1:]
    else:
        # If no rows and columns are available.
        colHeaders = []
        rowStarters = []

    # Allows to update the table with new information
    # Takes those updates rows and columns
    # Counts the rows and columns
    # Updates the total pages and sets then refreshes.
    def entryUpdate():
        nonlocal maxPages, maxSets, maxRows, maxColumns, rowStarters, colHeaders
        colHeaders = tableStored[0]
        rowStarters = tableStored[1:]
        maxRows = len(rowStarters)
        maxColumns = len(colHeaders)
        maxPages, maxSets = TVnavi.totalNavi(maxRows, maxColumns, limiterColumns, limiterRows)
        refreshContents()

    # Sets a limit
    maxRows = len(rowStarters)
    maxColumns = len(colHeaders)
    maxPages, maxSets = TVnavi.totalNavi(maxRows, maxColumns, limiterColumns, limiterRows)

    # Sets the positions for start and end of columns.
    firColumn = 0
    endColumn = limiterColumns

    # Tracks the counts for columns and rows.
    firSet = 0
    firPage = 0


    # Refreshes the contents for sets
    def refreshContents():
        displayHeaders = colHeaders[firColumn:endColumn]

        added = []
        removed = []
        edited = []

        if compareMode == True:
            added, removed, edited = compareMicroservice.compareTables(oldData, [colHeaders] + rowStarters)

        # Number of columns into a list.
        numColumns = limiterColumns
        amtColumns = range(numColumns)
        listTable = list(amtColumns)

        # Sets them into a table
        tableColrow["columns"] = listTable

        # Added column storage.
        addedColumns = []

        # A added column check.
        if compareMode == True:
            for add in added:
                if add[0] == "column":
                    addedColumns.append(add[1])

        # Removed column storage.
        removedColumns = []

        # A removed column check.
        if compareMode == True:
            for remove in removed:
                if remove[0] == "column":
                    removedColumns.append(remove[1])

        # Starts at 0
        # Displays columns heading and width
        # Moves columns over to the next.
        # Allows columns to have numbers to read easier.
        startAt = 0
        for each in displayHeaders:
            if firColumn + startAt in sortedDirection:
                if sortedDirection[firColumn + startAt] == True:
                    sortText = " (Asc)"
                else:
                    sortText = " (Des)"
            else:
                sortText = ""

            # Checks if a column was added if so add [G]
            if firColumn + startAt in addedColumns:
                tableColrow.heading(startAt, text=f"({startAt + firColumn + 1}) {each} [G]{sortText}", command = lambda a=firColumn + startAt: sortedCols(a))
            else:
                tableColrow.heading(startAt, text=f"({startAt + firColumn + 1}) {each}{sortText}", command = lambda a=firColumn + startAt: sortedCols(a))
            tableColrow.column(startAt, width=75, minwidth=70)
            startAt = startAt + 1

        for displayed in tableColrow.get_children():
            tableColrow.delete(displayed)

        startRow = firPage * limiterRows
        endRow = startRow + limiterRows


        # Adds the rows to the table.
        # Allows for rows to have their own numbers to easily read.
        for dataRows in rowStarters[startRow:endRow]:

            # Grabs all the values for the columns.
            displayValues = dataRows[firColumn:endColumn]

            # Checks for added columns.
            if compareMode == True:
                for column in addedColumns:
                    if column >= firColumn and column < endColumn:
                        displayValues[column - firColumn] = str(displayValues[column - firColumn]) + " [G]"

            # Adds the row to the table.
            rowItem = tableColrow.insert("", "end", text=f"({startRow + 1})", values=displayValues)

            # Checks if the row was added.
            if compareMode == True:
                for add in added:
                    if add[0] == "row" and add[1] == startRow + 1:
                        tableColrow.item(rowItem, tags=("added",))

            # Continues to move to the next row
            startRow = startRow + 1

        # Highlight the new rows as green.
        tableColrow.tag_configure("added", background="lightgreen")

        # A check for original table for display
        # Gets the headers from the selected columns
        if oldTableColrow:
            displayHeaders = oldData[0][firColumn:endColumn]

            oldTableColrow["columns"] = listTable

            startAt = 0

            # Then adds the headers to the original table.
            # Before adding it clears the old rows.
            for each in displayHeaders:
                oldTableColrow.heading(startAt, text=f"({startAt + firColumn + 1}) {each}")
                oldTableColrow.column(startAt, width=75, minwidth=70)
                startAt = startAt + 1

            for displayed in oldTableColrow.get_children():
                oldTableColrow.delete(displayed)

            # Gets the Start and End rows for the select page.
            startRow = firPage * limiterRows
            endRow = startRow + limiterRows

            # Then adds the original rows for the sam page and columns.
            for dataRows in oldData[1:][startRow:endRow]:

                displayValues = dataRows[firColumn:endColumn]

                # Checks for removed columns.
                if compareMode == True:
                    for column in removedColumns:
                        if column >= firColumn and column < endColumn:
                            displayValues[column - firColumn] = str(displayValues[column - firColumn]) + " [R]"

                # Adds the original row to the table.
                rowItem = oldTableColrow.insert("","end", text=f"({startRow + 1})", values=displayValues)

                # Checks if the row was removed.
                if compareMode == True:
                    for remove in removed:
                        if remove[0] == "row" and remove[1] == startRow + 1:
                            oldTableColrow.item(rowItem, tags=("removed",))

                # Continues checking.
                startRow = startRow + 1

            # Removed rows turn red.
            oldTableColrow.tag_configure("removed", background="lightcoral")

    # Sorting direction for columns
    sortedDirection = {}

    # User Story Sort
    # Clears the asc and des.
    # Selected columns get sorted
    def sortedCols(column):
        for click in list(sortedDirection):
            if click != column:
                del sortedDirection[click]
        sort.sortedCols(rowStarters, column, sortedDirection)
        # Uses this function to update the table.
        refreshContents()

    # This allows search bar to find data in the table
    # by typing into the search bar and
    # if nothing in entered it returns nothing.
    def searchData():
        findData = searchSelection.get().lower()
        if not findData:
            return
        search.searchData(tableDisplay, rowStarters, colHeaders, limiterRows, limiterColumns, findData)
    
    # use nonlocal since they will be using variables
    # outside their definitions.
    # made a few adjustments.
    # We use nonlocal because if it was in the definitions it
    # would reset to 0 everytime.
    def pageClicks(selected):
        nonlocal firPage
        firPage = TVnavi.pageClicks(selected, firPage, maxPages)
        pageCounter.config(text=f"Page {firPage + 1} of {maxPages}")
        refreshContents()

    # Goes through pages by 1
    def pageRight(keyEvent):
        pageClicks(1)

    # Goes back through pages by 1
    def pageLeft(keyEvent):
        pageClicks(-1)

    # Displays correct clicks on button
    # This moves through the sets and columns instead of pages.
    def setClicks(selected):
        nonlocal firSet, firColumn, endColumn
        firSet, firColumn, endColumn = TVnavi.setClicks(selected, firSet, limiterColumns, maxSets)
        setCounter.config(text=f"{firSet + 1} of {maxSets}")
        refreshContents()

    # Goes through sets by 1
    def setUp(keyEvent):
        setClicks(1)

    # Goes back through sets by 1
    def setDown(keyEvent):
        setClicks(-1)


    # tkinter Keys bound to arrow right, left, up, and down.
    tableColrow.bind("<Right>", pageRight)
    tableColrow.bind("<Left>", pageLeft)
    tableColrow.bind("<Up>", setUp)
    tableColrow.bind("<Down>", setDown)
    tableColrow.focus_set()

    # Search button to be able to search.
    searchButton = kin.Button(searchHold, text="Search", command=searchData, font=("Courier New", 12, "bold", "underline"), foreground="green")
    searchButton.pack(side="left")

    guidance.naviHover("Allows the user to search for\n"
                       "specific information within the table.", searchButton)

    def closeTable():
        tableDisplay.destroy()

    # Allows for the page and set counters and buttons.
    pageCounter, setCounter = TVnavi.buttonNavi(pageClicks, pageHold, maxPages, maxSets, setHold, setClicks)

    # We imported time to pass a non-func test
    # This tests how fast they load
    nonFunc2 = time.perf_counter()
    refreshContents()
    endFunc2 = time.perf_counter()
    calcFunc2 = endFunc2 - nonFunc2
    infoBox.see("end")

    command.helpCommand(infoBox, tableStored, entryUpdate, closeTable, calcFunc2)
    
    tableDisplay.mainloop()