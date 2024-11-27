"""
GUI image functionality. Handles both PIL and Tkinter images. When necessary
keeps a class attribute of stored images to not have them garbage collected.

Created on 16 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
import tkinter as tk
from tkinter import PhotoImage as TkPhoto
from PIL import Image as PILImage
from PIL.ImageTk import PhotoImage

from ._type_root import Root
from lib.utils import FileUtils

class ImageUtil:

	ICON_PATH: str = FileUtils.getResourcePath("icon.png")
	# class level storage of images to not be garbage collected
	_image_store: list = [] 

	@staticmethod
	def iconPhoto() -> TkPhoto:
		""" Standard icon for application. To properly generate must be called
		after 'root' is instantiated.

		:return: tkinter PhotoImage of application icon
		:rtype: TkPhoto
		"""
		return TkPhoto(file=ImageUtil.ICON_PATH)

	@staticmethod
	def iconPilImageTk(width: int, height: int) -> PhotoImage:
		""" Create and return a PIL.ImageTk PhotoImage.
		
		:param width: width to set on image
		:type width: int
		:param height: height to set on image
		:type height: int
		:return: _description_
		:rtype: PhotoImage
		"""
		pil = PILImage.open(ImageUtil.ICON_PATH).resize((width, height))
		return PhotoImage(pil)

	@staticmethod
	def placeCanvasIconInParent(parent: Root, icon: PhotoImage, bg: str, 
		width: int, height: int, px: int = 0, py: int = 0):
		""" Helper to add image to canvas for display in tkinter Frames.
		Internally stores icon to stop garbage collection.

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
		# store image
		ImageUtil._image_store.append(icon)

		#update for proper frame height
		parent.update()
		parent.update_idletasks()

		frame = tk.Frame(parent, bg=bg)
		frame.grid(row=0, column=0, padx=px, pady=py, sticky=tk.NSEW)
		canvas = tk.Canvas(frame, width=width, height=height, bg=bg, bd=0, 
			highlightthickness=0, relief=tk.RIDGE)
		canvas.pack()
		canvas.create_image(int(width/2), int(height/2), image=icon)