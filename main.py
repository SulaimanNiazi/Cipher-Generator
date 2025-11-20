from tkinter import Tk, Label, Text, Button, messagebox, Frame, Scrollbar, Entry
from tkinter.ttk import Treeview

class CipherGenerator:
    def __init__(self):
        self.window = Tk()
        self.window.title('Cipher Generator')
        self.window.geometry('1000x500')
        self.window.minsize(700, 300)

        # Configure grid layout (3 equal columns)
        self.window.columnconfigure(0, weight=1)
        self.window.columnconfigure(1, weight=1, minsize=200)
        self.window.columnconfigure(2, weight=1)
        self.window.rowconfigure(0, weight=1)
        self.window.rowconfigure(1, weight=100)
        self.window.rowconfigure(2, weight=1)
        
        def copy_to_clipboard(text_widget):
            data = text_widget.get("1.0", "end").strip()
            self.window.clipboard_clear()
            self.window.clipboard_append(data)
            messagebox.showinfo("Success", "Text copied to clipboard!")

        # Deciphered section
        Label(self.window, text="Enter Normal / Deciphered text:", anchor="w").grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.decText = Text(self.window, height=20)
        self.decText.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.decText.bind("<Return>", self.encipher)
        Button(self.window, text="Copy to Clipboard", command=lambda: copy_to_clipboard(self.decText)).grid(row=2, column=0, sticky="nsew", padx=10, pady=10)

        # Enciphered section
        Label(self.window, text="Enter Ciphered text:", anchor="w").grid(row=0, column=2, sticky="nsew", padx=10, pady=10)
        self.encText = Text(self.window, height=20)
        self.encText.grid(row=1, column=2, sticky="nsew", padx=10, pady=10)
        self.encText.bind("<Return>", self.decipher)
        Button(self.window, text="Copy to Clipboard", command=lambda: copy_to_clipboard(self.encText)).grid(row=2, column=2, sticky="nsew", padx=10, pady=10)

        # Cipher table section
        Label(self.window, text="Cipher Table:", anchor="w").grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

        tableFrame = Frame(self.window)
        tableFrame.grid(row=1, column=1, rowspan=2, sticky="nsew", padx=10, pady=10)
        scrollY = Scrollbar(tableFrame, orient="vertical")
        scrollX = Scrollbar(tableFrame, orient="horizontal")
        
        self.table = Treeview(tableFrame, columns=('Col1', 'Col2'), show='headings', yscrollcommand=scrollY.set, xscrollcommand=scrollX.set)
        self.table.heading("Col1", text="Find")
        self.table.heading("Col2", text="Replace")
        self.table.column("Col1", width=80, anchor="center", stretch=False)
        self.table.column("Col2", width=80, anchor="center", stretch=False)

        scrollX.config(command=self.table.xview)
        scrollX.pack(side="bottom", fill="x")
        scrollY.config(command=self.table.yview)
        scrollY.pack(side="right", fill="y")

        self.table.pack(side="left", fill="both", expand=True)

        self.table.tag_configure('oddrow', background="#d3d3d3")
        self.table.tag_configure('evenrow', background="#aaaaaa")
        
        def onDoubleClick(event):
            region = self.table.identify("region", event.x, event.y)
            if region != "cell": return  # prevents editing headers

            # Get ID codes of coordinates
            row = self.table.identify_row(event.y)
            col = self.table.identify_column(event.x)
            if not row or not col: return

            entry = Entry(self.table)
            x, y, w, h = self.table.bbox(row, col)
            entry.place(x=x, y=y, width=w, height=h)
            oldVal = self.table.set(row, col)
            entry.insert(0, oldVal)
            entry.focus()

            def cancelEdit(event=None): entry.destroy()
            def saveEdit(event):
                entered = entry.get()
                entry.destroy()

                # Make Replace end with space or start with space if Find does.
                if entered and col=="#2":
                    find = self.table.set(row, "#1")
                    if find:
                        start, end = find[0] == ' ', find[-1] == ' '
                        if start ^ (entered[0] == ' '): entered = ' ' + entered if start else entered[1:]
                        if end ^ (entered[-1] == ' '): entered = entered + ' ' if end else entered[:-1]
                self.table.set(row, col, entered)
                
                self.simpleCiphers = []
                self.swapCiphers = []
                rows = []
                finds = []
                for item in self.table.get_children():
                    values = self.table.item(item)["values"]
                    if len(values)==2:
                        if values[0].strip():
                            if values[0] in finds: messagebox.showerror("Duplication Error", "Cannot Find the same string twice.")
                            else:
                                opposite = [values[1], values[0]]
                                if values[1] and opposite in rows: 
                                    self.simpleCiphers.remove(opposite)
                                    self.swapCiphers.append(opposite)
                                else: self.simpleCiphers.append(values)
                                rows.append(values)
                                finds.append(values[0])
                        elif values[1]: messagebox.showerror("Entry Error", "Specify string to find before specifying replacement.")

                self.table.delete(*self.table.get_children())
                rows += [['','']]
                for i in range(len(rows)): self.table.insert("", "end", values=rows[i], tags=('evenrow' if i % 2 == 0 else 'oddrow',))

            entry.bind("<FocusOut>", saveEdit)
            entry.bind("<Return>", saveEdit)
            entry.bind("<Escape>", cancelEdit)
        
        self.table.bind("<Double-1>", onDoubleClick)
        self.table.insert("", "end", tags=("oddrow",))
        
    def encipher(self, event=None):
        self.encText.delete("1.0", "end")
        text = self.decText.get("1.0", "end").strip()
        if text:
            words = [f' {w} ' for w in text.split() if w]
            print(words)
            
            output = " ".join(word.strip() for word in words)

            self.encText.insert("1.0", output)

    def decipher(self, event=None):
        self.decText.delete("1.0", "end")
        text = self.encText.get("1.0", "end").strip()
        if text:
            words = [f' {w} ' for w in text.split() if w]
            print(words)
            
            output = " ".join(word.strip() for word in words)

            self.decText.insert("1.0", output)

if __name__== "__main__":
    app = CipherGenerator()
    app.window.mainloop()