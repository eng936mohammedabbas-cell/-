import os
import tkinter as tk
from tkinter import messagebox, filedialog
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ==============================================================================
# واجهة عصرية مطورة لمشروع: Fe3O4@SiO2-Humic Acid
# - خط عربي واضح وكبير (Segoe UI)
# - أزرار عصرية مسطحة مع تأثير مرور الماوس (Hover Effects)
# - بطاقات عرض منفصلة للأوزان لسهولة القراءة
# - تصحيح اتجاه النصوص العربية في الرسوم البيانية تلقائياً
# ==============================================================================

class ModernButton(tk.Button):
    def __init__(self, master, bg_color, hover_color, **kwargs):
        super().__init__(
            master,
            bg=bg_color,
            activebackground=hover_color,
            fg="white",
            activeforeground="white",
            bd=0,
            relief=tk.FLAT,
            cursor="hand2",
            **kwargs
        )
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.bind("<Enter>", lambda e: self.config(bg=self.hover_color))
        self.bind("<Leave>", lambda e: self.config(bg=self.bg_color))


class ResearchSimulatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("محاكاة وحاسبة تصنيع Fe3O4@SiO2-Humic Acid")
        self.root.geometry("1280x820")
        self.root.minsize(1100, 740)
        self.root.configure(bg="#EEF2F6")

        # محاولة تكبير النافذة تلقائياً على ويندوز
        try:
            self.root.state("zoomed")
        except Exception:
            pass

        self.df_kinetics = None
        self.df_ph = None
        self.df_isotherm = None
        self.prep_summary = {}

        # إعدادات الخطوط العصرية الكبيرة
        self.font_header = ("Segoe UI", 17, "bold")
        self.font_sub = ("Segoe UI", 10)
        self.font_section = ("Segoe UI", 12, "bold")
        self.font_label = ("Segoe UI", 11, "bold")
        self.font_input = ("Segoe UI", 12, "bold")
        self.font_card_val = ("Segoe UI", 14, "bold")
        self.font_btn = ("Segoe UI", 11, "bold")

        self._build_ui()
        self.run_calculations()

    def _build_ui(self):
        # 1. الشريط العلوي العصري
        header = tk.Frame(self.root, bg="#0F172A", pady=14, padx=20)
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text="🧪  منظومة حسابات التحضير ومحاكاة الامتزاز  |  Fe3O4@SiO2 - Humic Acid",
            font=self.font_header,
            fg="#F8FAFC",
            bg="#0F172A"
        ).pack(side=tk.RIGHT)

        tk.Label(
            header,
            text="إصدار الواجهة العصرية v3.0",
            font=self.font_sub,
            fg="#94A3B8",
            bg="#0F172A"
        ).pack(side=tk.LEFT)

        # خط سفلي ملون تحت الهيدر
        tk.Frame(self.root, bg="#3B82F6", height=3).pack(fill=tk.X)

        # 2. الحاوية الرئيسية
        main_frame = tk.Frame(self.root, bg="#EEF2F6", padx=16, pady=16)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- اللوحة اليمنى (التحكم والنتائج والأزرار) ---
        control_panel = tk.Frame(main_frame, bg="#FFFFFF", padx=18, pady=18, width=430, highlightbackground="#CBD5E1", highlightthickness=1)
        control_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(14, 0))
        control_panel.pack_propagate(False)

        # قسم 1: إعدادات النسبة والتركيز
        tk.Label(control_panel, text="1. إعدادات تحضير القلب المغناطيسي (Fe3O4)", font=self.font_section, bg="#FFFFFF", fg="#0F172A").pack(anchor="e", pady=(0, 10))

        self.ratio_var = tk.StringVar(value="1:1")
        ratio_box = tk.Frame(control_panel, bg="#F8FAFC", padx=10, pady=8, highlightbackground="#E2E8F0", highlightthickness=1)
        ratio_box.pack(fill=tk.X, pady=(0, 10))

        tk.Label(ratio_box, text="النسبة المولية (Fe2+ : Fe3+):", font=self.font_label, bg="#F8FAFC", fg="#334155").pack(anchor="e", pady=(0, 4))

        rb1 = tk.Radiobutton(
            ratio_box,
            text="نسبة  1 : 1  (تعويض الأكسدة)",
            variable=self.ratio_var,
            value="1:1",
            font=("Segoe UI", 11),
            bg="#F8FAFC",
            fg="#0F172A",
            activebackground="#F8FAFC",
            selectcolor="#DBEAFE",
            cursor="hand2",
            command=self.run_calculations
        )
        rb1.pack(anchor="e", pady=2)

        rb2 = tk.Radiobutton(
            ratio_box,
            text="نسبة  1 : 2  (النسبة القياسية)",
            variable=self.ratio_var,
            value="1:2",
            font=("Segoe UI", 11),
            bg="#F8FAFC",
            fg="#0F172A",
            activebackground="#F8FAFC",
            selectcolor="#DBEAFE",
            cursor="hand2",
            command=self.run_calculations
        )
        rb2.pack(anchor="e", pady=2)

        # حقول الإدخال (الحجم والتركيز)
        inputs_frame = tk.Frame(control_panel, bg="#FFFFFF")
        inputs_frame.pack(fill=tk.X, pady=6)

        # الحجم
        row1 = tk.Frame(inputs_frame, bg="#FFFFFF", pady=4)
        row1.pack(fill=tk.X)
        tk.Label(row1, text="الحجم الكلي (mL):", font=self.font_label, bg="#FFFFFF", fg="#334155").pack(side=tk.RIGHT)
        self.vol_entry = tk.Entry(row1, font=self.font_input, width=12, justify="center", bg="#F8FAFC", fg="#0F172A", relief=tk.SOLID, bd=1)
        self.vol_entry.insert(0, "50")
        self.vol_entry.pack(side=tk.LEFT, ipady=4)

        # التركيز
        row2 = tk.Frame(inputs_frame, bg="#FFFFFF", pady=4)
        row2.pack(fill=tk.X)
        tk.Label(row2, text="التركيز الكلي (M):", font=self.font_label, bg="#FFFFFF", fg="#334155").pack(side=tk.RIGHT)
        self.conc_entry = tk.Entry(row2, font=self.font_input, width=12, justify="center", bg="#F8FAFC", fg="#0F172A", relief=tk.SOLID, bd=1)
        self.conc_entry.insert(0, "0.2")
        self.conc_entry.pack(side=tk.LEFT, ipady=4)

        # زر التحديث العصري
        ModernButton(
            control_panel,
            bg_color="#2563EB",
            hover_color="#1D4ED8",
            text="🔄  تحديث الحسابات والمحاكاة",
            font=self.font_btn,
            pady=10,
            command=self.run_calculations
        ).pack(fill=tk.X, pady=(8, 14))

        # قسم 2: بطاقات الأوزان المطلوبة للمختبر
        tk.Label(control_panel, text="2. الأوزان المطلوبة للمختبر:", font=self.font_section, bg="#FFFFFF", fg="#0F172A").pack(anchor="e", pady=(0, 8))

        # بطاقة الحديد الثنائي
        card_fe2 = tk.Frame(control_panel, bg="#EFF6FF", padx=12, pady=8, highlightbackground="#BFDBFE", highlightthickness=1)
        card_fe2.pack(fill=tk.X, pady=4)
        tk.Label(card_fe2, text="كلوريد الحديد الثنائي (FeCl2·4H2O):", font=("Segoe UI", 10, "bold"), bg="#EFF6FF", fg="#1E40AF").pack(anchor="e")
        self.lbl_fe2_val = tk.Label(card_fe2, text="0.000 g", font=self.font_card_val, bg="#EFF6FF", fg="#0F172A")
        self.lbl_fe2_val.pack(anchor="w")

        # بطاقة الحديد الثلاثي
        card_fe3 = tk.Frame(control_panel, bg="#FEF2F2", padx=12, pady=8, highlightbackground="#FECACA", highlightthickness=1)
        card_fe3.pack(fill=tk.X, pady=4)
        tk.Label(card_fe3, text="كلوريد الحديد الثلاثي (FeCl3·6H2O):", font=("Segoe UI", 10, "bold"), bg="#FEF2F2", fg="#991B1B").pack(anchor="e")
        self.lbl_fe3_val = tk.Label(card_fe3, text="0.000 g", font=self.font_card_val, bg="#FEF2F2", fg="#0F172A")
        self.lbl_fe3_val.pack(anchor="w")

        # بطاقة الناتج النظري
        card_prod = tk.Frame(control_panel, bg="#F0FDF4", padx=12, pady=8, highlightbackground="#BBF7D0", highlightthickness=1)
        card_prod.pack(fill=tk.X, pady=4)
        tk.Label(card_prod, text="الناتج النظري المتوقع (Fe3O4):", font=("Segoe UI", 10, "bold"), bg="#F0FDF4", fg="#166534").pack(anchor="e")
        self.lbl_prod_val = tk.Label(card_prod, text="0.000 g", font=self.font_card_val, bg="#F0FDF4", fg="#0F172A")
        self.lbl_prod_val.pack(anchor="w")

        # قسم 3: أزرار الحفظ والتصدير العصرية
        tk.Label(control_panel, text="3. حفظ وتصدير النتائج:", font=self.font_section, bg="#FFFFFF", fg="#0F172A").pack(anchor="e", pady=(14, 8))

        ModernButton(
            control_panel,
            bg_color="#059669",
            hover_color="#047857",
            text="🖼️  حفظ المخططات كصورة (PNG / PDF)",
            font=self.font_btn,
            pady=9,
            command=self.save_charts
        ).pack(fill=tk.X, pady=4)

        ModernButton(
            control_panel,
            bg_color="#D97706",
            hover_color="#B45309",
            text="📊  تصدير الجداول إلى Excel (.xlsx)",
            font=self.font_btn,
            pady=9,
            command=self.save_excel
        ).pack(fill=tk.X, pady=4)

        ModernButton(
            control_panel,
            bg_color="#4F46E5",
            hover_color="#4338CA",
            text="📄  حفظ تقرير الأوزان المختبرية (.txt)",
            font=self.font_btn,
            pady=9,
            command=self.save_report
        ).pack(fill=tk.X, pady=4)

        # --- اللوحة اليسرى (الرسوم البيانية التفاعلية) ---
        chart_panel = tk.Frame(main_frame, bg="#FFFFFF", padx=12, pady=12, highlightbackground="#CBD5E1", highlightthickness=1)
        chart_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        plt.rcParams["font.sans-serif"] = ["Segoe UI", "Tahoma", "Arial", "DejaVu Sans"]
        plt.rcParams["axes.unicode_minus"] = False

        self.fig, self.axes = plt.subplots(2, 2, figsize=(8.2, 6.8), dpi=100)
        self.fig.patch.set_facecolor("#FFFFFF")
        self.fig.subplots_adjust(hspace=0.45, wspace=0.32, left=0.09, right=0.96, top=0.92, bottom=0.09)

        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_panel)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def run_calculations(self):
        try:
            vol_ml = float(self.vol_entry.get())
            total_conc = float(self.conc_entry.get())
            if vol_ml <= 0 or total_conc <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("خطأ في الإدخال", "يرجى إدخال أرقام صحيحة موجبة للحجم والتركيز.")
            return

        ratio_str = self.ratio_var.get()
        mw_fe2 = 198.81   # FeCl2.4H2O
        mw_fe3 = 270.30   # FeCl3.6H2O
        mw_fe3o4 = 231.53 # Fe3O4

        vol_L = vol_ml / 1000.0

        if ratio_str == "1:1":
            conc_fe2 = total_conc * 0.5
            conc_fe3 = total_conc * 0.5
            yield_factor = 0.94
        else:
            conc_fe2 = total_conc * (1.0 / 3.0)
            conc_fe3 = total_conc * (2.0 / 3.0)
            yield_factor = 1.00

        mass_fe2 = conc_fe2 * vol_L * mw_fe2
        mass_fe3 = conc_fe3 * vol_L * mw_fe3

        moles_fe2 = conc_fe2 * vol_L
        moles_fe3 = conc_fe3 * vol_L
        theoretical_moles = min(moles_fe2, moles_fe3 / 2.0)
        theoretical_mass = theoretical_moles * mw_fe3o4

        self.prep_summary = {
            "Ratio": ratio_str,
            "Volume_mL": vol_ml,
            "Total_Conc_M": total_conc,
            "Conc_Fe2_M": round(conc_fe2, 4),
            "Conc_Fe3_M": round(conc_fe3, 4),
            "Mass_FeCl2_4H2O_g": round(mass_fe2, 3),
            "Mass_FeCl3_6H2O_g": round(mass_fe3, 3),
            "Theoretical_Fe3O4_g": round(theoretical_mass, 3)
        }

        # تحديث البطاقات بخط كبير وواضح
        self.lbl_fe2_val.config(text=f"{mass_fe2:.3f} g   ({conc_fe2:.3f} M)")
        self.lbl_fe3_val.config(text=f"{mass_fe3:.3f} g   ({conc_fe3:.3f} M)")
        self.lbl_prod_val.config(text=f"{theoretical_mass:.3f} g")

        # تحديث بيانات المحاكاة
        time = np.linspace(0, 120, 121)
        qe_bare = 45.0 * yield_factor
        qe_sio2 = 60.0 * yield_factor
        qe_ha = 135.0 * yield_factor
        k2 = 0.0015

        qt_bare = (k2 * (qe_bare**2) * time) / (1 + k2 * qe_bare * time)
        qt_sio2 = (k2 * (qe_sio2**2) * time) / (1 + k2 * qe_sio2 * time)
        qt_ha = (k2 * (qe_ha**2) * time) / (1 + k2 * qe_ha * time)

        self.df_kinetics = pd.DataFrame({
            "Time_min": time,
            "qt_Bare_Fe3O4_mg_g": np.round(qt_bare, 2),
            "qt_Fe3O4_SiO2_mg_g": np.round(qt_sio2, 2),
            "qt_Fe3O4_SiO2_HA_mg_g": np.round(qt_ha, 2)
        })

        ph_values = np.arange(2, 12, 1)
        removal_ph = (96.5 * yield_factor) * np.exp(-0.5 * ((ph_values - 5.5) / 2.8) ** 2)
        self.df_ph = pd.DataFrame({
            "pH": ph_values,
            "Removal_Efficiency_Percent": np.round(removal_ph, 2)
        })

        ce_values = np.linspace(5, 200, 40)
        q_max = 148.0 * yield_factor
        k_L = 0.045
        qe_langmuir = (q_max * k_L * ce_values) / (1 + k_L * ce_values)
        self.df_isotherm = pd.DataFrame({
            "Equilibrium_Conc_Ce_mg_L": np.round(ce_values, 2),
            "Adsorption_Capacity_qe_mg_g": np.round(qe_langmuir, 2)
        })

        self._update_plots(ratio_str, mass_fe2, mass_fe3)

    def _update_plots(self, ratio_str, mass_fe2, mass_fe3):
        for ax in self.axes.flat:
            ax.clear()
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.tick_params(labelsize=10)

        # الرسم 1: أوزان الأملاح
        ax1 = self.axes[0, 0]
        bars = ax1.bar(
            ["FeCl2·4H2O\n(Fe2+)", "FeCl3·6H2O\n(Fe3+)"],
            [mass_fe2, mass_fe3],
            color=["#2563EB", "#DC2626"],
            width=0.45
        )
        ax1.set_title(f"1. Required Salt Masses (Ratio {ratio_str})", fontsize=11, fontweight="bold", color="#0F172A", pad=10)
        ax1.set_ylabel("Mass (g)", fontsize=10, fontweight="bold", color="#334155")
        max_m = max(mass_fe2, mass_fe3)
        ax1.set_ylim(0, max_m * 1.28)
        for bar in bars:
            yval = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2.0, yval + (max_m * 0.04), f"{yval:.3f} g", ha="center", fontweight="bold", fontsize=10, color="#0F172A")
        ax1.grid(axis="y", ls="--", alpha=0.4)

        # الرسم 2: حركية الامتزاز عبر الزمن
        ax2 = self.axes[0, 1]
        ax2.plot(self.df_kinetics["Time_min"], self.df_kinetics["qt_Fe3O4_SiO2_HA_mg_g"], label="Fe3O4@SiO2-HA (Final)", color="#059669", lw=2.5)
        ax2.plot(self.df_kinetics["Time_min"], self.df_kinetics["qt_Fe3O4_SiO2_mg_g"], label="Fe3O4@SiO2", color="#2563EB", ls="--", lw=2.0)
        ax2.plot(self.df_kinetics["Time_min"], self.df_kinetics["qt_Bare_Fe3O4_mg_g"], label="Bare Fe3O4", color="#7C3AED", ls=":", lw=2.0)
        ax2.set_title("2. Adsorption Kinetics (Contact Time)", fontsize=11, fontweight="bold", color="#0F172A", pad=10)
        ax2.set_xlabel("Time (min)", fontsize=10, fontweight="bold", color="#334155")
        ax2.set_ylabel("Capacity qt (mg/g)", fontsize=10, fontweight="bold", color="#334155")
        ax2.legend(fontsize=9, frameon=True, facecolor="#F8FAFC")
        ax2.grid(True, ls="--", alpha=0.4)

        # الرسم 3: تأثير درجة الحموضة pH
        ax3 = self.axes[1, 0]
        ax3.plot(self.df_ph["pH"], self.df_ph["Removal_Efficiency_Percent"], marker="o", markersize=6, color="#D97706", lw=2.4)
        ax3.fill_between(self.df_ph["pH"], self.df_ph["Removal_Efficiency_Percent"], color="#FEF3C7", alpha=0.5)
        ax3.set_title("3. Effect of Solution pH", fontsize=11, fontweight="bold", color="#0F172A", pad=10)
        ax3.set_xlabel("Solution pH", fontsize=10, fontweight="bold", color="#334155")
        ax3.set_ylabel("Removal Efficiency (%)", fontsize=10, fontweight="bold", color="#334155")
        ax3.set_ylim(0, 108)
        ax3.grid(True, ls="--", alpha=0.4)

        # الرسم 4: نموذج لانغموير
        ax4 = self.axes[1, 1]
        ax4.plot(self.df_isotherm["Equilibrium_Conc_Ce_mg_L"], self.df_isotherm["Adsorption_Capacity_qe_mg_g"], color="#4F46E5", lw=2.5)
        ax4.fill_between(self.df_isotherm["Equilibrium_Conc_Ce_mg_L"], self.df_isotherm["Adsorption_Capacity_qe_mg_g"], color="#E0E7FF", alpha=0.5)
        ax4.set_title("4. Langmuir Adsorption Isotherm", fontsize=11, fontweight="bold", color="#0F172A", pad=10)
        ax4.set_xlabel("Equilibrium Conc. Ce (mg/L)", fontsize=10, fontweight="bold", color="#334155")
        ax4.set_ylabel("Capacity qe (mg/g)", fontsize=10, fontweight="bold", color="#334155")
        ax4.grid(True, ls="--", alpha=0.4)

        self.canvas.draw()

    def save_charts(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("PDF Document", "*.pdf")],
            initialfile=f"Simulation_Charts_{self.ratio_var.get().replace(':', '-')}.png",
            title="حفظ المخططات البيانية"
        )
        if file_path:
            self.fig.savefig(file_path, dpi=300, bbox_inches="tight")
            messagebox.showinfo("تم الحفظ بنجاح", f"تم حفظ المخططات البيانية بدقة عالية في:\n{file_path}")

    def save_excel(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel Workbook", "*.xlsx")],
            initialfile=f"Research_Data_{self.ratio_var.get().replace(':', '-')}.xlsx",
            title="تصدير البيانات إلى Excel"
        )
        if file_path:
            df_prep = pd.DataFrame([self.prep_summary])
            with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
                df_prep.to_excel(writer, sheet_name="Lab_Preparation", index=False)
                self.df_kinetics.to_excel(writer, sheet_name="Kinetics_Time", index=False)
                self.df_ph.to_excel(writer, sheet_name="pH_Effect", index=False)
                self.df_isotherm.to_excel(writer, sheet_name="Langmuir_Isotherm", index=False)
            messagebox.showinfo("تم التصدير بنجاح", f"تم حفظ ملف Excel بنجاح في:\n{file_path}")

    def save_report(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt")],
            initialfile=f"Lab_Recipe_{self.ratio_var.get().replace(':', '-')}.txt",
            title="حفظ تقرير الأوزان المختبرية"
        )
        if file_path:
            p = self.prep_summary
            report = (
                "==============================================================\n"
                "تقرير حسابات تحضير جسيمات Fe3O4 النانوية (الترسيب المشترك)\n"
                "==============================================================\n"
                f"النسبة المولية المختارة (Fe2+ : Fe3+) : {p['Ratio']}\n"
                f"الحجم الكلي للمحلول                  : {p['Volume_mL']} mL\n"
                f"التركيز المولاري الكلي               : {p['Total_Conc_M']} M\n"
                "--------------------------------------------------------------\n"
                f"1. وزن كلوريد الحديد الثنائي (FeCl2.4H2O) : {p['Mass_FeCl2_4H2O_g']} g  (تركيز {p['Conc_Fe2_M']} M)\n"
                f"2. وزن كلوريد الحديد الثلاثي (FeCl3.6H2O): {p['Mass_FeCl3_6H2O_g']} g  (تركيز {p['Conc_Fe3_M']} M)\n"
                f"3. الناتج النظري المتوقع من Fe3O4        : {p['Theoretical_Fe3O4_g']} g\n"
                "==============================================================\n"
            )
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(report)
            messagebox.showinfo("تم الحفظ بنجاح", f"تم حفظ التقرير النصي بنجاح في:\n{file_path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = ResearchSimulatorApp(root)
    root.mainloop()
