from functools import partial
import tkinter as tk

from lib.tk_stdout import TkStdOut

def sendWarning(widget):
	widget.appendMessage('Warning', 'WARNING')

def sendError(widget):
	widget.appendMessage('Error', 'ERROR')

def addRandomTagAndPost(widget):
	import random
	import string

	tag = ''.join(random.choices(string.ascii_letters + string.digits, 
		k=8))
	widget.addNewTextTag(tag, 'blue') #assign your color here
	t = "Random tag: " + tag
	widget.appendMessage(t, tag)

if __name__ == "__main__":
		
	root = tk.Tk()
	# 

	root.title("Tk StdOut")
	frame = tk.Frame(root, width=500, height=500)
	frame.pack(expand=False, fill=tk.BOTH)
	stdout = TkStdOut(frame)
	tk.Button(frame, text='warn', command=partial(sendWarning, stdout)).pack()
	tk.Button(frame, text='error', command=partial(sendError, stdout)).pack()
	tk.Button(frame, text='random tag', 
		command=partial(addRandomTagAndPost, stdout)).pack()
	tk.Button(frame, text="reset", command= lambda: stdout.reset()).pack()
	stdout.pack()

	for i in range(0,10):
		t = "Counting...." + str(i)
		stdout.appendMessage(t)
	

	root.mainloop()

	

	

