from tkinter import Tk, Label, Text, Button, messagebox, Frame, Scrollbar, Entry
from tkinter.ttk import Treeview

class CipherGenerator:
    def __init__(self):
        self.window = Tk()
        self.window.title("Cipher Generator")
        self.window.geometry("1000x500")
        self.window.minsize(700, 300)

        # Configure grid layout (3 equal columns)
        self.window.columnconfigure(0, weight=1)
        self.window.columnconfigure(1, weight=1, minsize=280)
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
        
        columns=("Col1", "Col2", "Col3")
        self.table = Treeview(tableFrame, columns=columns, show="headings", yscrollcommand=scrollY.set, xscrollcommand=scrollX.set)
        for column, text in zip(columns, ("Order", "Find", "Replace")):
            self.table.heading(column, text=text)
            self.table.column(column, width=80, anchor="center", stretch=False)

        scrollX.config(command=self.table.xview)
        scrollX.pack(side="bottom", fill="x")
        scrollY.config(command=self.table.yview)
        scrollY.pack(side="right", fill="y")

        self.table.pack(side="left", fill="both", expand=True)

        self.table.tag_configure("odd", background="#d3d3d3")
        self.table.tag_configure("even", background="#aaaaaa")

        self.ciphers = []
        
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
            prev = self.table.set(row, col)
            entry.insert(0, prev)
            entry.focus()

            def cancel(event): entry.destroy()
            def save(event):
                entered = str(entry.get())
                entry.destroy()
                if entered == prev: return

                fullRow = [self.table.set(row, f"#{n}") for n in range(1, 4)]
                backupOrder = lambda: rows[-1][0] if rows else "1"

                if col == "#1":
                    try: 
                        order = abs(int(entered.strip()))
                        entered = str(order) if order else "1"
                    except: entered = backupOrder()

                elif col == "#2":
                    if entered.strip():
                        for cipher in self.ciphers:
                            if entered == cipher[1]:
                                messagebox.showerror("Duplication Error", "Cannot Find the same string twice.")
                                return
                
                elif col == "#3":
                    if fullRow[1]:
                        if entered:
                            end, start = [fullRow[1][n] == " " for n in range(-1, 1)]
                            if start ^ (entered[0] == " "): entered = " " + entered if start else entered[1:]
                            if end ^ (entered[-1] == " "): entered = entered + " " if end else entered[:-1]
                    else:
                        messagebox.showerror("Entry Error", "Specify string to find before specifying replacement.")
                        return

                self.table.set(row, col, entered)
                values = []
                self.ciphers = []
                rows = []
                for item in self.table.get_children():
                    value = self.table.item(item)["values"]
                    if value[1].strip():
                        opposite = [value[2], value[1]]
                        if opposite[0] and opposite in values: 
                            for i in range(len(self.ciphers)):
                                if opposite == self.ciphers[i][1:]:
                                    rows[rows.index(self.ciphers[i])][0] = value[0]
                                    break
                        self.ciphers.append(value)
                        rows.append(value)
                        values.append(value[1:])

                self.table.delete(*self.table.get_children())
                rows.sort(key=lambda r: r[0])
                rows += [[backupOrder(), "", ""]]
                for i in range(len(rows)): self.table.insert("", "end", values=rows[i], tags=("odd" if i % 2 else "even",))

            entry.bind("<FocusOut>", save)
            entry.bind("<Return>", save)
            entry.bind("<Escape>", cancel)
        
        self.table.bind("<Double-1>", onDoubleClick)
        self.table.insert("", "end", values=["1", "", ""],tags=("odd",))
        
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