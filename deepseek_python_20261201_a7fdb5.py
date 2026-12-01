#!/usr/bin/env python3
"""
DDR4 Mapper GUI
- List 1 (CSV): number, pin_name, label
- Symbol file : pincacheXCKU040.txt
- JOIN by pin number, sort by symbol X,Y, export CSV
"""
import re
import csv
import uuid
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from dataclasses import dataclass, field


# ---------------- core logic (from CLI version) ----------------

def match_paren(text, start):
    d, i, q, e = 0, start, False, False
    while i < len(text):
        c = text[i]
        if q:
            if e:
                e = False
            elif c == '\\':
                e = True
            elif c == '"':
                q = False
        else:
            if c == '"':
                q = True
            elif c == '(':
                d += 1
            elif c == ')':
                d -= 1
                if d == 0:
                    return i
        i += 1
    return -1


@dataclass
class SymbolPin:
    bank: int
    ptype: str
    number: str
    pin_name: str
    x: float
    y: float


def parse_symbol(path):
    text = Path(path).read_text(encoding='utf-8')
    pins = []
    for m in re.finditer(r'\(symbol\s+"XCKU040-FBVA676_\d+_1"', text):
        s = m.start()
        e = match_paren(text, s)
        if e < 0:
            continue
        blk = text[s:e + 1]
        bm = re.search(r'\(text\s+"(?:I/O\s+)?Bank\s+(\d+)"', blk)
        bank = int(bm.group(1)) if bm else 0
        i = 0
        while i < len(blk):
            pm = re.search(r'\(pin\s+(\w+)\s+line', blk[i:])
            if not pm:
                break
            ps = i + pm.start()
            pe = match_paren(blk, ps)
            if pe < 0:
                break
            pb = blk[ps:pe + 1]
            at = re.search(r'\(at\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?\d+)\)', pb)
            nm = re.search(r'\(name\s+"([^"]*)"', pb)
            nu = re.search(r'\(number\s+"([^"]*)"', pb)
            if at and nm and nu:
                pins.append(SymbolPin(
                    bank=bank, ptype=pm.group(1),
                    number=nu.group(1), pin_name=nm.group(1),
                    x=float(at.group(1)), y=float(at.group(2)),
                ))
            i = pe + 1
    return pins


def parse_list1(path):
    out = {}
    with open(path, newline='', encoding='utf-8-sig') as f:
        for row in csv.reader(f):
            if not row or not row[0].strip():
                continue
            if row[0].strip().lower() in ('number', 'pin_number', 'ball', 'pin'):
                continue
            num = row[0].strip()
            name = row[1].strip() if len(row) > 1 else ''
            lbl = row[2].strip() if len(row) > 2 else ''
            out[num] = (name, lbl)
    return out


@dataclass
class ResultRow:
    bank: int
    pin_number: str
    symbol_pin_name: str
    list1_pin_name: str
    label: str
    symbol_x: float
    symbol_y: float
    name_match: str = ''


def build_rows(list1, pins):
    rows = []
    for p in pins:
        l1_name, l1_label = list1.get(p.number, ('', ''))
        label = l1_label if l1_label else 'unconnect'
        rows.append(ResultRow(
            bank=p.bank, pin_number=p.number,
            symbol_pin_name=p.pin_name, list1_pin_name=l1_name,
            label=label, symbol_x=p.x, symbol_y=p.y,
            name_match='' if (not l1_name or l1_name == p.pin_name)
                       else f'MISMATCH: {l1_name}',
        ))
    return rows


def sort_rows(rows, order):
    if order == 'visual':
        return sorted(rows, key=lambda r: (r.bank, -r.symbol_y, r.symbol_x))
    return sorted(rows, key=lambda r: (r.bank, r.symbol_y, r.symbol_x))


# ---------------- GUI ----------------

class App(tk.Tk):
    COLS = [
        ('bank', 'Bank', 55, 'center'),
        ('pin_number', 'Ball', 70, 'center'),
        ('symbol_pin_name', 'Symbol Pin Name', 300, 'w'),
        ('label', 'Connected Label', 180, 'w'),
        ('symbol_x', 'X', 60, 'e'),
        ('symbol_y', 'Y', 70, 'e'),
        ('name_match', 'Check', 180, 'w'),
    ]

    def __init__(self):
        super().__init__()
        self.title('DDR4 Mapper — XCKU040')
        self.geometry('1180x680')
        self.minsize(900, 500)

        self.list1_path = tk.StringVar()
        self.symbol_path = tk.StringVar(value='pincacheXCKU040.txt')
        self.output_path = tk.StringVar(value='ddr4_mapping.csv')
        self.order_var = tk.StringVar(value='symbol')
        self.status_var = tk.StringVar(value='Ready.')

        self._all_rows = []
        self._build_ui()

    def _build_ui(self):
        top = ttk.Frame(self, padding=(12, 10))
        top.pack(fill='x')

        # Row 1: List 1
        ttk.Label(top, text='List 1 (CSV):', width=14).grid(row=0, column=0, sticky='w')
        ttk.Entry(top, textvariable=self.list1_path).grid(row=0, column=1, sticky='ew', padx=(0, 6))
        ttk.Button(top, text='Browse…', command=self._pick_list1).grid(row=0, column=2, sticky='ew')

        # Row 2: Symbol
        ttk.Label(top, text='Symbol file:', width=14).grid(row=1, column=0, sticky='w', pady=(6, 0))
        ttk.Entry(top, textvariable=self.symbol_path).grid(row=1, column=1, sticky='ew', padx=(0, 6), pady=(6, 0))
        ttk.Button(top, text='Browse…', command=self._pick_symbol).grid(row=1, column=2, sticky='ew', pady=(6, 0))

        # Row 3: Output
        ttk.Label(top, text='Output CSV:', width=14).grid(row=2, column=0, sticky='w', pady=(6, 0))
        ttk.Entry(top, textvariable=self.output_path).grid(row=2, column=1, sticky='ew', padx=(0, 6), pady=(6, 0))
        ttk.Button(top, text='Save as…', command=self._pick_output).grid(row=2, column=2, sticky='ew', pady=(6, 0))

        # Row 4: Order + buttons
        ctrl = ttk.Frame(top)
        ctrl.grid(row=3, column=0, columnspan=3, sticky='ew', pady=(10, 0))
        ttk.Label(ctrl, text='Sort order:').pack(side='left')
        ttk.Radiobutton(ctrl, text='Symbol (library Y asc)', variable=self.order_var,
                        value='symbol', command=self._re_sort).pack(side='left', padx=6)
        ttk.Radiobutton(ctrl, text='Visual (schematic top→bottom)', variable=self.order_var,
                        value='visual', command=self._re_sort).pack(side='left', padx=6)
        ttk.Button(ctrl, text='  Run  ', command=self.run).pack(side='right', padx=4)
        ttk.Button(ctrl, text='Export CSV', command=self.export).pack(side='right', padx=4)
        ttk.Button(ctrl, text='Export to KiCad Label', command=self.export_kicad).pack(side='right', padx=4)

        top.columnconfigure(1, weight=1)

        # Preview table
        table_frame = ttk.Frame(self, padding=(12, 6))
        table_frame.pack(fill='both', expand=True)

        self.tree = ttk.Treeview(table_frame, columns=[c[0] for c in self.COLS],
                                 show='headings', selectmode='browse')
        for key, title, width, anchor in self.COLS:
            self.tree.heading(key, text=title,
                              command=lambda k=key: self._sort_by_column(k))
            self.tree.column(key, width=width, anchor=anchor,
                             stretch=(key == 'symbol_pin_name'))

        vsb = ttk.Scrollbar(table_frame, orient='vertical', command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.tree.tag_configure('mismatch', background='#ffd9d9')
        self.tree.tag_configure('empty', foreground='#888')

        # Status bar
        status = ttk.Frame(self, padding=(12, 6))
        status.pack(fill='x')
        ttk.Label(status, textvariable=self.status_var).pack(side='left')

    # ---------- file pickers ----------
    def _pick_list1(self):
        p = filedialog.askopenfilename(
            title='Select List 1 CSV',
            filetypes=[('CSV', '*.csv'), ('All files', '*.*')])
        if p:
            self.list1_path.set(p)

    def _pick_symbol(self):
        p = filedialog.askopenfilename(
            title='Select symbol file',
            filetypes=[('Text', '*.txt'), ('All files', '*.*')])
        if p:
            self.symbol_path.set(p)

    def _pick_output(self):
        p = filedialog.asksaveasfilename(
            title='Save mapping CSV',
            defaultextension='.csv',
            filetypes=[('CSV', '*.csv')])
        if p:
            self.output_path.set(p)

    # ---------- run / preview ----------
    def run(self):
        try:
            l1 = parse_list1(self.list1_path.get())
            sym = parse_symbol(self.symbol_path.get())
            self._all_rows = build_rows(l1, sym)
            self._orphans = sorted(set(l1) - {p.number for p in sym})
            self._re_sort()
        except Exception as ex:
            messagebox.showerror('Error', f'{type(ex).__name__}: {ex}')
            return

        labeled = sum(1 for r in self._all_rows if r.label)
        mism = sum(1 for r in self._all_rows if r.name_match)
        self.status_var.set(
            f'{len(self._all_rows)} symbol I/O pins | {labeled} connected | '
            f'{mism} name mismatches | {len(self._orphans)} List-1 orphans'
        )

    def _re_sort(self):
        if not self._all_rows:
            return
        self._all_rows = sort_rows(self._all_rows, self.order_var.get())
        self._populate_tree(self._all_rows)

    def _populate_tree(self, rows):
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            tags = []
            if r.name_match:
                tags.append('mismatch')
            if not r.label:
                tags.append('empty')
            self.tree.insert('', 'end', values=(
                r.bank, r.pin_number, r.symbol_pin_name,
                r.label or '—', f'{r.symbol_x:.2f}', f'{r.symbol_y:.2f}',
                r.name_match,
            ), tags=tags)

    def _sort_by_column(self, key):
        if not self._all_rows:
            return
        numeric = key in ('bank', 'symbol_x', 'symbol_y')
        rev = getattr(self, '_sort_rev', {}).get(key, False)
        self._all_rows.sort(
            key=lambda r: (getattr(r, key) if numeric else getattr(r, key).lower()),
            reverse=rev,
        )
        self._sort_rev = getattr(self, '_sort_rev', {})
        self._sort_rev[key] = not rev
        self._populate_tree(self._all_rows)

    # ---------- export ----------
    def export(self):
        if not self._all_rows:
            messagebox.showinfo('Nothing to export', 'Run a mapping first.')
            return
        try:
            with open(self.output_path.get(), 'w', newline='', encoding='utf-8') as f:
                w = csv.writer(f)
                w.writerow(['bank', 'pin_number', 'symbol_pin_name', 'label',
                            'symbol_x', 'symbol_y', 'name_match'])
                for r in self._all_rows:
                    w.writerow([r.bank, r.pin_number, r.symbol_pin_name,
                                r.label, r.symbol_x, r.symbol_y, r.name_match])
        except Exception as ex:
            messagebox.showerror('Write failed', f'{type(ex).__name__}: {ex}')
            return
        messagebox.showinfo(
            'Exported',
            f'{len(self._all_rows)} rows → {self.output_path.get()}\n\n'
            f'List-1 orphans: {len(self._orphans)}'
            + (f"\n{sorted(self._orphans)}" if self._orphans else '')
        )

    # ---------- export to KiCad global labels ----------
    def export_kicad(self):
        if not self._all_rows:
            messagebox.showinfo('Nothing to export', 'Run a mapping first.')
            return
        try:
            lines = []
            y = 0.0
            pitch = 2.54 # pitch when paste to kicad schematic editor
            for r in self._all_rows:
                label = r.label if r.label and r.label != 'unconnect' else r.symbol_pin_name
                lines.append(
                    f'(global_label "{label}"\n'
                    f'\t(shape input)\n'
                    f'\t(at 0 {y:.2f} 0)\n'
                    f'\t(fields_autoplaced yes)\n'
                    f'\t(effects\n'
                    f'\t\t(font (size 1.27 1.27))\n'
                    f'\t\t(justify left)\n'
                    f'\t)\n'
                    f'\t(uuid "{uuid.uuid4()}")\n'
                    f')'
                )
                y += pitch
            text = '\n'.join(lines) + '\n'
            self.clipboard_clear()
            self.clipboard_append(text)
        except Exception as ex:
            messagebox.showerror('Copy failed', f'{type(ex).__name__}: {ex}')
            return
        messagebox.showinfo(
            'Copied to clipboard',
            f'{len(self._all_rows)} KiCad global labels copied.\n'
            f'Paste into KiCad schematic editor.'
        )


if __name__ == '__main__':
    App().mainloop()