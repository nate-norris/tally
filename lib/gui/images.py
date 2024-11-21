"""
GUI image functionality.

Created on 16 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
import tkinter as tk
from tkinter import PhotoImage as TkPhoto
from PIL import Image as PILImage
from PIL.ImageTk import PhotoImage

from ._union_root import Root
from lib.utils import FileUtils

ICON_PATH = FileUtils.getResourcePath('icon.png')

def iconPhoto() -> TkPhoto:
	""" Standard icon for application. To properly generate must be called
	after 'root' is instantiated.

	:return: tkinter PhotoImage of application icon
	:rtype: TkPhoto
	"""
	return TkPhoto(file=ICON_PATH)

def iconPilImageTk(width: int, height: int) -> PhotoImage:
	""" Create and return a PIL.ImageTk PhotoImage.
	
	:param width: width to set on image
	:type width: int
	:param height: height to set on image
	:type height: int
	:return: _description_
	:rtype: PhotoImage
	"""
	pil = PILImage.open(ICON_PATH).resize((width, height))
	return PhotoImage(pil)

def placeCanvasIconInParent(parent: Root, icon: PhotoImage, bg: str, 
	width: int, height: int, px: int = 0, py: int = 0):
	""" Helper to add image to canvas for display in tkinter Frames.

	:param parent: root to place canvas icon
	:type parent: Root
	:param icon: the image to be placed
	:type icon: PhotoImage
	:param bg: background color
	:type bg: str
	:param width: width of image
	:type width: int
	:param height: height of image
	:type height: int
	:param px: x padding, defaults to 0
	:type px: int, optional
	:param py: y padding, defaults to 0
	:type py: int, optional
	"""
	#update for proper frame height
	parent.update()
	parent.update_idletasks()

	frame = tk.Frame(parent, bg=bg)
	frame.grid(row=0, column=0, padx=px, pady=py, sticky=tk.NSEW)
	canvas = tk.Canvas(frame, width=width, height=height, bg=bg, bd=0, 
		highlightthickness=0, relief=tk.RIDGE)
	canvas.pack()
	canvas.create_image(int(width/2), int(height/2), image=icon)