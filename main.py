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

                oldRow = [self.table.set(row, f"#{n}") for n in range(1, 4)]
                if col != "#2" and not oldRow[1]:
                    messagebox.showerror("Entry Error", "Specify string to find first.")
                    return
                newRow = oldRow.copy()
                newRow[int(col[-1])-1] = entered
                newOrder = lambda: str(int(self.ciphers[-1][0]) + 1 if self.ciphers else 1)
                isAnti = lambda c1, c2: c2[1:] == [c1[2], c1[1]]

                if col == "#1":
                    next = int(newOrder())
                    try: 
                        order = abs(int(entered.strip()))
                        if order >= next: raise ValueError()
                        elif order: entered = str(order) 
                        else: entered = "1"
                    except: entered = str(next - 1)
                    
                    count = len(self.ciphers)
                    for i in range(count):
                        if self.ciphers[i] == oldRow or isAnti(self.ciphers[i], oldRow): self.ciphers[i][0] = entered
                        elif entered == self.ciphers[i][0]: self.ciphers[i][0] = prev

                    self.ciphers.sort(key=lambda r: int(r[0]))
                    self.table.delete(*self.table.get_children())
                    rows = self.ciphers + [[str(next), "", ""]]
                    for i in range(len(rows)): self.table.insert("", "end", values=rows[i], tags=("odd" if i % 2 else "even",))

                else:
                    if col == "#2":
                        if entered.strip():
                            for cipher in self.ciphers:
                                if entered == cipher[1]:
                                    messagebox.showerror("Duplication Error", "Cannot Find the same string twice.")
                                    return
                        
                        else: 
                            self.ciphers.remove(oldRow)
                            reorder = {order: str(i + 1) for i, order in enumerate(sorted(set([c[0] for c in self.ciphers]), key=int))}
                            self.table.delete(*self.table.get_children())
                            count = len(self.ciphers)
                            for i in range(count):
                                self.ciphers[i][0] = reorder[self.ciphers[i][0]]
                                self.table.insert("", "end", values=self.ciphers[i], tags=("odd" if i % 2 else "even",))
                            self.table.insert("", "end", values=[newOrder(), "", ""], tags=("odd" if count % 2 else "even",))
                            return
                    
                    elif col == "#3":
                        if entered:
                            end, start = [oldRow[1][n] == " " for n in range(-1, 1)]
                            if start ^ (entered[0] == " "): newRow[2] = entered = " " + entered if start else entered[1:]
                            if end ^ (entered[-1] == " "): newRow[2] = entered = entered + " " if end else entered[:-1]

                    self.ciphers.append(newRow)
                    self.table.set(row, col, entered)

                    if oldRow in self.ciphers: self.ciphers.remove(oldRow)
                    else: self.table.insert("", "end", values=[newOrder(), "", ""], tags=("odd" if len(self.ciphers) % 2 else "even",))
                    
                    if newRow[2] or oldRow[2]:
                        count = len(self.ciphers)
                        orders = []
                        changed = False
                        for i in range(count):
                            if isAnti(self.ciphers[i], oldRow):
                                self.ciphers[i][0] = newOrder()
                                changed = True
                            if isAnti(self.ciphers[i], newRow):
                                self.ciphers[i][0] = newRow[0]
                                changed = True
                            if self.ciphers[i][0] not in orders: orders.append(self.ciphers[i][0])

                        if changed:
                            self.ciphers.sort(key=lambda r: int(r[0]))
                            reorder = {order: str(i + 1) for i, order in enumerate(sorted(orders, key=int))}

                            self.table.delete(*self.table.get_children())
                            for i in range(count):
                                self.ciphers[i][0] = reorder[self.ciphers[i][0]]
                                self.table.insert("", "end", values=self.ciphers[i], tags=("odd" if i % 2 else "even",))
                            self.table.insert("", "end", values=[newOrder(), "", ""], tags=("odd" if count % 2 else "even",))

            entry.bind("<FocusOut>", save)
            entry.bind("<Return>", save)
            entry.bind("<Escape>", cancel)
        
        self.table.bind("<Double-1>", onDoubleClick)
        self.table.insert("", "end", values=["1", "", ""],tags=("even",))
        
    def encipher(self, event=None):
        self.encText.delete("1.0", "end")
        text = self.decText.get("1.0", "end").strip()
        if text:
            words = [f" {w} " for w in text.replace(". ", " . ").split() if w]
            
            if self.ciphers:
                order = 1
                ciphers = [[]]
                for cipher in self.ciphers:
                    if cipher[0] != str(order):
                        order+=1
                        ciphers.append([])
                    ciphers[-1].append(cipher[1:])

                for cipher in ciphers:
                    for i in range(len(words)):
                        if words[i] != " . ": words[i] = "".join(cipher[0][0] if c == cipher[0][1] else cipher[0][1] if c == cipher[0][0] else c for c in words[i]) if len(cipher)==2 else words[i].replace(cipher[0][0], cipher[0][1])
            
            output = " ".join(word.strip() for word in words).replace(" .", ".")

            self.encText.insert("1.0", output)

    def decipher(self, event=None):
        self.decText.delete("1.0", "end")
        text = self.encText.get("1.0", "end").strip()
        if text:
            words = [f' {w} ' for w in text.split() if w]
            
            if self.ciphers:
                order = 0
                ciphers = []
                for cipher in self.ciphers:
                    if cipher[2]:
                        if cipher[0] != str(order):
                            order+=1
                            ciphers.append([])
                        ciphers[-1].append([cipher[2], cipher[1]])

                for cipher in ciphers:
                    for i in range(len(words)):
                        if words[i] != " . ": words[i] = "".join(cipher[0][0] if c == cipher[0][1] else cipher[0][1] if c == cipher[0][0] else c for c in words[i]) if len(cipher)==2 else words[i].replace(cipher[0][0], cipher[0][1])
            
            
            output = " ".join(word.strip() for word in words)

            self.decText.insert("1.0", output)

if __name__== "__main__":
    app = CipherGenerator()
    app.window.mainloop()