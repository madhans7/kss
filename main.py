import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path

try:
    import customtkinter as ctk
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    CUSTOMTK_AVAILABLE = True
except ImportError:
    ctk = None
    CUSTOMTK_AVAILABLE = False

from invoice_pdf import generate_invoice_pdf


if CUSTOMTK_AVAILABLE:
    class AppFrame(ctk.CTkFrame):
        pass

    class AppLabel(ctk.CTkLabel):
        pass

    class AppEntry(ttk.Entry):
        pass

    class AppButton(ctk.CTkButton):
        pass

    class AppCombobox(ttk.Combobox):
        pass
else:
    class AppFrame(ttk.Frame):
        pass

    class AppLabel(ttk.Label):
        pass

    class AppEntry(ttk.Entry):
        pass

    class AppButton(ttk.Button):
        pass

    class AppCombobox(ttk.Combobox):
        pass


class BillingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sri Sapthagiri Stone Crusher")
        self.root.geometry("1320x900")
        self.root.minsize(1200, 820)
        self.root.configure(bg="#0f172a" if CUSTOMTK_AVAILABLE else "#f5f7fb")

        self.project_dir = Path(__file__).resolve().parent
        self.invoices_dir = self.project_dir / "invoices"
        self.invoices_dir.mkdir(exist_ok=True)
        self.assets_dir = self.project_dir / "assets"
        self.assets_dir.mkdir(exist_ok=True)

        self.company_logo = self.assets_dir / "logo.png"
        self.company_stamp = self.assets_dir / "stamp.png"

        self.build_ui()
        self.load_defaults()

    def build_ui(self):
        main_container = AppFrame(self.root)
        main_container.pack(fill="both", expand=True, padx=16, pady=16)

        if CUSTOMTK_AVAILABLE:
            main_container.configure(fg_color="#111827")

        title = AppLabel(main_container, text="Sri Sapthagiri Stone Crusher", font=("Segoe UI", 22, "bold"))
        title.pack(pady=(0, 12))

        notebook = ttk.Notebook(main_container)
        notebook.pack(fill="both", expand=True)

        info_frame = ttk.Frame(notebook)
        billing_frame = ttk.Frame(notebook)
        notebook.add(info_frame, text="Invoice Details")
        notebook.add(billing_frame, text="Products & Billing")

        self.create_company_section(info_frame)
        self.create_customer_section(info_frame)
        self.create_invoice_section(info_frame)
        self.create_billing_section(billing_frame)

        button_bar = AppFrame(main_container)
        button_bar.pack(fill="x", pady=(12, 4))
        if CUSTOMTK_AVAILABLE:
            button_bar.configure(fg_color="transparent")

        AppButton(button_bar, text="Generate PDF", command=self.generate_invoice).pack(side="left", padx=(0, 10))
        AppButton(button_bar, text="Print Invoice", command=self.print_invoice).pack(side="left", padx=(0, 10))
        AppButton(button_bar, text="Reset", command=self.reset_form).pack(side="left")

        self.status_var = tk.StringVar(value="Ready")
        status = AppLabel(main_container, textvariable=self.status_var, font=("Segoe UI", 10))
        status.pack(anchor="w", pady=(8, 0))

    def create_company_section(self, parent):
        section = ttk.LabelFrame(parent, text="Company Details", padding=12)
        section.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_columnconfigure(1, weight=1)

        self.company_name_var = tk.StringVar(value="Sri Sapthagiri Stone Crusher")
        self.company_gstin_var = tk.StringVar(value="29EEZPK0201L1Z2")
        self.company_address_var = tk.StringVar(value="PHANIYAPURA VILLAGE, POTHALKATTI POST, HARAPANAHALLI, VIJAYANAGARA DIST - 583125")
        self.company_phone_var = tk.StringVar(value="9008527222")
        self.company_email_var = tk.StringVar(value="")

        self.add_form_row(section, "Company Name", self.company_name_var, 0)
        self.add_form_row(section, "GSTIN", self.company_gstin_var, 1)
        self.add_form_row(section, "Address", self.company_address_var, 2)
        self.add_form_row(section, "Phone", self.company_phone_var, 3)
        self.add_form_row(section, "Email", self.company_email_var, 4)

    def create_customer_section(self, parent):
        section = ttk.LabelFrame(parent, text="Customer Details", padding=12)
        section.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        self.customer_name_var = tk.StringVar(value="M/s. ABC Traders")
        self.customer_gstin_var = tk.StringVar(value="27AAACC1234D1Z5")
        self.customer_address_var = tk.StringVar(value="Shop No. 4, Main Market, Pune")
        self.customer_phone_var = tk.StringVar(value="+91 91234 56789")
        self.customer_state_var = tk.StringVar(value="Maharashtra")
        self.customer_place_var = tk.StringVar(value="Pune")

        self.add_form_row(section, "Customer Name", self.customer_name_var, 0)
        self.add_form_row(section, "GSTIN", self.customer_gstin_var, 1)
        self.add_form_row(section, "Address", self.customer_address_var, 2)
        self.add_form_row(section, "Phone", self.customer_phone_var, 3)
        self.add_form_row(section, "State", self.customer_state_var, 4)
        self.add_form_row(section, "Place", self.customer_place_var, 5)

    def create_invoice_section(self, parent):
        section = ttk.LabelFrame(parent, text="Invoice Configuration", padding=12)
        section.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

        self.invoice_no_var = tk.StringVar(value=self.generate_invoice_number())
        self.invoice_date_var = tk.StringVar(value=datetime.now().strftime("%d-%m-%Y"))
        self.due_date_var = tk.StringVar(value=datetime.now().strftime("%d-%m-%Y"))
        self.notes_var = tk.StringVar(value="Thank you for your business.")
        self.tax_type_var = tk.StringVar(value="CGST/SGST")
        self.delivery_note_var = tk.StringVar(value="")
        self.mode_payment_var = tk.StringVar(value="")
        self.reference_var = tk.StringVar(value="")
        self.other_reference_var = tk.StringVar(value="")
        self.buyer_order_var = tk.StringVar(value="")
        self.dispatch_doc_var = tk.StringVar(value="")
        self.delivery_note_date_var = tk.StringVar(value="")
        self.dispatched_through_var = tk.StringVar(value="")
        self.destination_var = tk.StringVar(value="")
        self.bill_of_lading_var = tk.StringVar(value="")
        self.vehicle_no_var = tk.StringVar(value="")

        self.add_form_row(section, "Invoice No", self.invoice_no_var, 0)
        self.add_form_row(section, "Invoice Date", self.invoice_date_var, 1)
        self.add_form_row(section, "Due Date", self.due_date_var, 2)
        self.add_form_row(section, "Notes", self.notes_var, 3)

        ttk.Label(section, text="Tax Type").grid(row=4, column=0, sticky="w", pady=6)
        cb = AppCombobox(section, values=["CGST/SGST", "IGST"], textvariable=self.tax_type_var, state="readonly")
        cb.grid(row=4, column=1, sticky="ew", pady=6)
        self.tax_type_var.trace_add("write", lambda *_: self.recalculate_totals())

    def create_billing_section(self, parent):
        section = ttk.LabelFrame(parent, text="Products", padding=12)
        section.pack(fill="both", expand=True, padx=10, pady=10)

        header = ttk.Frame(section)
        header.pack(fill="x", pady=(0, 6))
        ttk.Label(header, text="Item", width=16, anchor="w").pack(side="left")
        ttk.Label(header, text="HSN/SAC", width=10, anchor="w").pack(side="left", padx=(8, 0))
        ttk.Label(header, text="Qty", width=8, anchor="w").pack(side="left", padx=(8, 0))
        ttk.Label(header, text="Rate", width=9, anchor="w").pack(side="left", padx=(8, 0))
        ttk.Label(header, text="GST %", width=8, anchor="w").pack(side="left", padx=(8, 0))
        ttk.Label(header, text="SGST %", width=8, anchor="w").pack(side="left", padx=(8, 0))
        ttk.Label(header, text="Per", width=8, anchor="w").pack(side="left", padx=(8, 0))
        ttk.Label(header, text="Amount", width=10, anchor="w").pack(side="left", padx=(8, 0))

        self.products_frame = ttk.Frame(section)
        self.products_frame.pack(fill="both", expand=True)

        summary_frame = ttk.LabelFrame(section, text="Summary", padding=10)
        summary_frame.pack(fill="x", pady=(12, 0))
        self.subtotal_var = tk.StringVar(value="0.00")
        self.cgst_var = tk.StringVar(value="0.00")
        self.sgst_var = tk.StringVar(value="0.00")
        self.igst_var = tk.StringVar(value="0.00")
        self.grand_total_var = tk.StringVar(value="0.00")

        self.add_summary_row(summary_frame, "Sub Total", self.subtotal_var, 0)
        self.add_summary_row(summary_frame, "CGST", self.cgst_var, 1)
        self.add_summary_row(summary_frame, "SGST", self.sgst_var, 2)
        self.add_summary_row(summary_frame, "IGST", self.igst_var, 3)
        self.add_summary_row(summary_frame, "Grand Total", self.grand_total_var, 4)

        self.product_rows = []
        self.add_product_row()

        bottom_bar = ttk.Frame(section)
        bottom_bar.pack(fill="x", pady=(10, 0))
        ttk.Button(bottom_bar, text="+ Add Product", command=self.add_product_row).pack(side="left")
        ttk.Button(bottom_bar, text="- Remove Last", command=self.remove_last_product_row).pack(side="left", padx=(8, 0))

    def add_form_row(self, parent, label_text, variable, row):
        ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky="w", pady=6)
        entry = AppEntry(parent, textvariable=variable)
        entry.grid(row=row, column=1, sticky="ew", padx=(8, 0), pady=6)
        parent.columnconfigure(1, weight=1)

    def add_summary_row(self, parent, label_text, variable, row):
        ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky="w", pady=4)
        ttk.Label(parent, textvariable=variable, font=("Segoe UI", 11, "bold")).grid(row=row, column=1, sticky="e", pady=4)

    def add_product_row(self):
        row_frame = ttk.Frame(self.products_frame)
        row_frame.pack(fill="x", pady=4)

        item_var = tk.StringVar(value="")
        hsn_var = tk.StringVar(value="250510")
        qty_var = tk.StringVar(value="1")
        rate_var = tk.StringVar(value="0")
        gst_var = tk.StringVar(value="18")
        sgst_var = tk.StringVar(value="18")
        unit_var = tk.StringVar(value="TON")
        amount_var = tk.StringVar(value="0.00")

        item_entry = AppEntry(row_frame, textvariable=item_var, width=18)
        item_entry.pack(side="left")

        hsn_entry = AppEntry(row_frame, textvariable=hsn_var, width=10)
        hsn_entry.pack(side="left", padx=(8, 0))

        qty_entry = AppEntry(row_frame, textvariable=qty_var, width=8)
        qty_entry.pack(side="left", padx=(8, 0))

        rate_entry = AppEntry(row_frame, textvariable=rate_var, width=10)
        rate_entry.pack(side="left", padx=(8, 0))

        gst_entry = AppEntry(row_frame, textvariable=gst_var, width=8)
        gst_entry.pack(side="left", padx=(8, 0))

        sgst_entry = AppEntry(row_frame, textvariable=sgst_var, width=8)
        sgst_entry.pack(side="left", padx=(8, 0))

        unit_entry = AppEntry(row_frame, textvariable=unit_var, width=8)
        unit_entry.pack(side="left", padx=(8, 0))

        amount_label = ttk.Label(row_frame, textvariable=amount_var, width=12, anchor="w")
        amount_label.pack(side="left", padx=(8, 0))

        def sync_sgst(*_):
            sgst_var.set(gst_var.get())
            self.recalculate_totals()

        for var in (item_var, qty_var, rate_var, gst_var, sgst_var, unit_var):
            if var is gst_var:
                var.trace_add("write", sync_sgst)
            else:
                var.trace_add("write", lambda *_: self.recalculate_totals())

        self.product_rows.append({
            "frame": row_frame,
            "item_var": item_var,
            "hsn_var": hsn_var,
            "qty_var": qty_var,
            "rate_var": rate_var,
            "gst_var": gst_var,
            "sgst_var": sgst_var,
            "unit_var": unit_var,
            "amount_var": amount_var,
        })
        self.recalculate_totals()

    def remove_last_product_row(self):
        if len(self.product_rows) <= 1:
            messagebox.showinfo("Info", "At least one product row is required.")
            return
        last_row = self.product_rows.pop()
        last_row["frame"].destroy()
        self.recalculate_totals()

    def recalculate_totals(self):
        subtotal = 0.0
        total_cgst = 0.0
        total_sgst = 0.0
        total_igst = 0.0

        tax_type = self.tax_type_var.get()
        for row in self.product_rows:
            try:
                qty = float(row["qty_var"].get() or 0)
                rate = float(row["rate_var"].get() or 0)
                gst = float(row["gst_var"].get() or 0)
            except ValueError:
                continue
            amount = qty * rate
            subtotal += amount
            if tax_type == "IGST":
                tax = amount * gst / 100
                total_igst += tax
            else:
                tax = amount * gst / 100
                total_cgst += tax / 2
                total_sgst += tax / 2

            row["amount_var"].set(f"{amount:,.2f}")

        self.subtotal_var.set(f"{subtotal:,.2f}")
        self.cgst_var.set(f"{total_cgst:,.2f}")
        self.sgst_var.set(f"{total_sgst:,.2f}")
        self.igst_var.set(f"{total_igst:,.2f}")
        grand_total = subtotal + total_cgst + total_sgst + total_igst
        self.grand_total_var.set(f"{grand_total:,.2f}")

    def load_defaults(self):
        self.recalculate_totals()

    def collect_invoice_data(self):
        items = []
        for row in self.product_rows:
            item_name = row["item_var"].get().strip()
            if not item_name:
                continue
            qty = float(row["qty_var"].get() or 0)
            rate = float(row["rate_var"].get() or 0)
            gst = float(row["gst_var"].get() or 0)
            unit = row["unit_var"].get().strip() or "PCS"
            hsn = row["hsn_var"].get().strip() or ""
            amount = qty * rate
            items.append({
                "name": item_name,
                "hsn": hsn,
                "quantity": qty,
                "rate": rate,
                "gst": gst,
                "unit": unit,
                "amount": amount,
            })

        if not items:
            raise ValueError("At least one product is required.")

        subtotal = sum(item["amount"] for item in items)
        if self.tax_type_var.get() == "IGST":
            total_tax = sum(item["amount"] * item["gst"] / 100 for item in items)
            cgst = 0.0
            sgst = 0.0
            igst = total_tax
        else:
            total_tax = sum(item["amount"] * item["gst"] / 100 for item in items)
            cgst = total_tax / 2
            sgst = total_tax / 2
            igst = 0.0

        grand_total = subtotal + total_tax

        return {
            "company_name": self.company_name_var.get().strip(),
            "company_gstin": self.company_gstin_var.get().strip(),
            "company_address": self.company_address_var.get().strip(),
            "company_phone": self.company_phone_var.get().strip(),
            "company_email": self.company_email_var.get().strip(),
            "customer_name": self.customer_name_var.get().strip(),
            "customer_gstin": self.customer_gstin_var.get().strip(),
            "customer_address": self.customer_address_var.get().strip(),
            "customer_phone": self.customer_phone_var.get().strip(),
            "customer_state": self.customer_state_var.get().strip(),
            "customer_place": self.customer_place_var.get().strip(),
            "invoice_no": self.invoice_no_var.get().strip(),
            "invoice_date": self.invoice_date_var.get().strip(),
            "due_date": self.due_date_var.get().strip(),
            "delivery_note": self.delivery_note_var.get().strip(),
            "mode_payment": self.mode_payment_var.get().strip(),
            "reference": self.reference_var.get().strip(),
            "other_reference": self.other_reference_var.get().strip(),
            "buyer_order": self.buyer_order_var.get().strip(),
            "dispatch_doc": self.dispatch_doc_var.get().strip(),
            "delivery_note_date": self.delivery_note_date_var.get().strip(),
            "dispatched_through": self.dispatched_through_var.get().strip(),
            "destination": self.destination_var.get().strip(),
            "bill_of_lading": self.bill_of_lading_var.get().strip(),
            "vehicle_no": self.vehicle_no_var.get().strip(),
            "notes": self.notes_var.get().strip(),
            "tax_type": self.tax_type_var.get(),
            "items": items,
            "subtotal": subtotal,
            "cgst": cgst,
            "sgst": sgst,
            "igst": igst,
            "grand_total": grand_total,
        }

    def generate_invoice(self):
        try:
            invoice_data = self.collect_invoice_data()
        except ValueError as exc:
            messagebox.showerror("Validation Error", str(exc))
            return

        output_path = self.invoices_dir / f"{invoice_data['invoice_no']}.pdf"
        try:
            generate_invoice_pdf(invoice_data, output_path, self.company_logo, self.company_stamp)
        except Exception as exc:
            messagebox.showerror("PDF Error", f"Unable to generate invoice: {exc}")
            return

        self.status_var.set(f"Invoice created: {output_path.name}")
        messagebox.showinfo("Success", f"Invoice saved to:\n{output_path}")

    def print_invoice(self):
        try:
            invoice_data = self.collect_invoice_data()
        except ValueError as exc:
            messagebox.showerror("Validation Error", str(exc))
            return

        output_path = self.invoices_dir / f"{invoice_data['invoice_no']}.pdf"
        try:
            generate_invoice_pdf(invoice_data, output_path, self.company_logo, self.company_stamp)
        except Exception as exc:
            messagebox.showerror("PDF Error", f"Unable to print invoice: {exc}")
            return

        try:
            if sys.platform.startswith("win"):
                os.startfile(output_path)
            else:
                os.system(f"xdg-open {output_path}")
            self.status_var.set(f"Opened invoice for printing: {output_path.name}")
        except Exception as exc:
            messagebox.showerror("Print Error", f"Could not open PDF: {exc}")

    def reset_form(self):
        self.invoice_no_var.set(self.generate_invoice_number())
        self.invoice_date_var.set(datetime.now().strftime("%d-%m-%Y"))
        self.due_date_var.set(datetime.now().strftime("%d-%m-%Y"))
        self.notes_var.set("Thank you for your business.")
        self.tax_type_var.set("CGST/SGST")

        while len(self.product_rows) > 1:
            self.remove_last_product_row()
        first_row = self.product_rows[0]
        first_row["item_var"].set("")
        first_row["qty_var"].set("1")
        first_row["rate_var"].set("0")
        first_row["gst_var"].set("18")
        first_row["unit_var"].set("PCS")
        first_row["amount_var"].set("0.00")
        self.recalculate_totals()
        self.status_var.set("Form reset")

    def generate_invoice_number(self):
        today = datetime.now().strftime("%Y%m%d")
        prefix = f"INV-{today}-"
        highest = 0
        for file in self.invoices_dir.glob("*.pdf"):
            try:
                suffix = file.stem.split("-")[-1]
                highest = max(highest, int(suffix))
            except ValueError:
                continue
        return prefix + str(highest + 1).zfill(3)


def main():
    if CUSTOMTK_AVAILABLE:
        ctk.set_appearance_mode("dark")
        root = ctk.CTk()
    else:
        root = tk.Tk()
        root.option_add("*Font", "Segoe UI 10")
    app = BillingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
