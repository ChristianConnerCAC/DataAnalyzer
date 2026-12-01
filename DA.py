import tkinter as kin
from tkinter import filedialog as fd
import csv
import TV
import guidance
import windowPosition

limiterRows = 10
limiterColumns = 10

# Allows access to the file library
# CSV files can be selected.
# Connected to libraryButton in midBox.
def csvFile():
    selectedFile = fd.askopenfilename(
        title="Find CSV File",
        filetypes=[("CSV", "*.csv")])
    if selectedFile:
        with open(selectedFile, "r", newline="") as file:
            readCSV = csv.reader(file)
            tableStored = list(readCSV)
        TV.tableView(tableStored, limiterRows, limiterColumns)

# An empty table to be created.
def createTable():
    tableStored = [[""], [""]]
    TV.tableView(tableStored, limiterRows, limiterColumns)


# kin.Tk allows creates the main window.
# .title sets the name in the bar.
# .geometry sets the width and height for the display.
mainDisplay = kin.Tk()
mainDisplay.title("Data Analyzer")
mainDisplay.geometry("1200x600")

# Creations of the Main Title.
# Shows at the top centered.
# .label creates a label in the display.
# .pack positions where that label goes.
# Using pady to make a title appear on the top of the screen.
title = kin.Label(mainDisplay)
title.pack(pady=5)

# Splits Data and Analzyer to accomodate for naviHover guidance
dataTitle = kin.Label(title, text="Data", font=("Courier New", 30, "bold", "underline"),
                          foreground="green")
dataTitle.pack(side="left")

analyzerTitle = kin.Label(title, text="Analyzer", font=("Courier New", 30))
analyzerTitle.pack(side="left")

guidance.naviHover("The Data Analyzer is a organization tool.\n"
                   "Users can import data or manually enter into tables\n"
                   "Users can organize, view, and edit their data.\n"
                   "Then easily export it.",dataTitle)


# .Frame creates a frame in mainDisplay.
# positions the notification in the center.
notifMessage = kin.Frame(mainDisplay)
notifMessage.pack(fill="x", padx=15)

# We add a bracket for decoration to hold the message
# on the left side.
leftBrkt = kin.Label(notifMessage, text="[", font=("Courier New", 50))
leftBrkt.pack(side="left")

# The Contents inside the left and right brackets
# Centered to make sure it stays between the brackets
# Using \n to not overflow into the brackets
# Starts the message on the left side.
insideNotif = kin.Label(
    notifMessage,
    text = "Welcome to the Data Analyzer, please either hover over \n"
            "Create Table, or Load CSV down below for more information.\n"
            "If you're lost any green, bolded, and / or underlined words, hover over them for guidance.",
    font = ("Courier New", 15),
    justify = "center"
)
insideNotif.pack(side="left", padx=5, expand=True)

# The window positioning grid in the center.
positionGrid = windowPosition.createGrid(mainDisplay, mainDisplay)
positionGrid.place(relx=0.5, rely=0.45, anchor="center")

# The right side bracket decoration to hold the message
rightBrkt = kin.Label(notifMessage, text="]", font=("Courier New", 50))
rightBrkt.pack(side="right")

# multipleTabs is a main frame that holds the entire section
# with the three boxes.
# it expands to fill the available space with expand=True.
# padx and pady add space around the frame.
multipleTabs = kin.Frame(mainDisplay)
multipleTabs.pack(fill="both", expand=True, padx=25, pady=(220,10))

# Creates titles above the squared sections
# Uses a fixed x and y position for the first title
# then uses relative x to space out the other titles.
createTitle = kin.Frame(multipleTabs)
createTitle.place(x=105, y=5)

createLabel = kin.Label(createTitle, text="Create", font=("Courier New", 15))
createLabel.pack(side="left")

tableHover = kin.Label(createTitle, text="Table", font=("Courier New", 15, "bold", "underline"), foreground="green")
tableHover.pack(side="left")

guidance.naviHover(" Click 'Confirm' below to create an empty table \n"
                   "Where you can manually enter your data.", tableHover)

# Splits Load and CSV to accomodate for naviHover guidance.
# Will do for the rest when implemented.
csvTitle = kin.Frame(multipleTabs)
csvTitle.place(relx=1/3, x=130, y=5)

loadTitle = kin.Label(csvTitle, text="Load", font=("Courier New", 15))
loadTitle.pack(side="left")

csvHover = kin.Label(csvTitle, text="CSV", font=("Courier New", 15, "bold", "underline"),
                     foreground="green")
csvHover.pack(side="left")
guidance.naviHover("Click the button below,\n"
                   "To access your File Library to\n"
                   "load a .CSV file into a Table.", csvHover)
kin.Label(multipleTabs, text = "", font=("Courier New", 15, "bold")).place(relx= 2/3, x=105, y=5)


# Now we add a frame inside multipleTabs that holds
# three independent boxes.
# x represents being placed on the left side edge.
# y represents being pushed down from the top
# relwidth fills the width set to 1
# relheight uses the full height set to 1
# We subtract 30 to offset from the 30 space at the top.
descBoxes = kin.Frame(multipleTabs)
descBoxes.place(x=0, y=30, relwidth=1, relheight=1, height=-30)

# columnconfigure allows us to set the grid
# 0 starts, weight of 1 to fill, and uniform with the other boxes
# copy and pasted for the other 2 sections.
# weight can have more space if set on 2 or 0 for no extra space.
descBoxes.columnconfigure(0, weight=1, uniform="infoBoxes")
descBoxes.columnconfigure(1, weight=1, uniform="infoBoxes")
descBoxes.columnconfigure(2, weight=1, uniform="infoBoxes")

# This is for the left box.
# Since we've been working with 225 we set height to 225.
# borderwidth sets the thickness.
# relief gives borders a solid look.
# .grid gives positioning.
# row set to 0, top or starting position.
# column set to 0,  leftmost or starting position.
# nsew means north, south, east, west
# this just expands the box on all corners.
leftBox = kin.Frame(descBoxes, height = 225, borderwidth = 1, relief = "solid")
leftBox.grid(row = 0, column = 0, sticky="nsew")

createButton = kin.Button(leftBox, text="Confirm", font=("Courier New", 12, "bold"), width=20, height=3, command=createTable)
createButton.pack(pady=(10,10))

createCost = kin.Label(leftBox, text="*Manual entry may take longer \n"
                       "than the other options", font=("Courier New", 9))
createCost.pack(anchor="center")

# repeated for middle box.
midBox = kin.Frame(descBoxes, height = 225, borderwidth = 1, relief = "solid")
midBox.grid(row = 0, column = 1, sticky="nsew")

# Local File Library
# This button when pressed should access your file library,
# using the def csvFile
libraryButton = kin.Button(midBox, text="File Library", font= ("Courier New", 12, "bold"), width=20, height = 3, command=csvFile)
libraryButton.pack(pady=(10, 10))

csvCost = kin.Label(midBox, text="*Faster than manually entering data \n"
                    "when a file is already available", font=("Courier New", 9))
csvCost.pack(anchor="center")

# repeated for right box.
rightBox = kin.Frame(descBoxes, height = 225, borderwidth = 1, relief = "solid")
rightBox.grid(row = 0, column = 2, sticky="nsew")

# Allows to stretch vertically with the available height.
descBoxes.rowconfigure(0, weight=1)

# .mainloop allows the window to be open.
mainDisplay.mainloop()