"""
PEM Electrolyzer Metrics Calculator

Semi-empirical electrochemical model for a PEM water electrolyzer stack.
Computes performance metrics (power, efficiency, H2 production, heat, water consumption)
from three operating inputs: temperature, pressure, and current.

Electrochemical model based on:
- Nernst equation for reversible voltage
- Butler-Volmer (arcsinh form) for activation overpotentials
- Springer et al. (1991) for Nafion membrane conductivity
- Concentration overvoltage via limiting current density
"""

import customtkinter as ctk
from tkinter import messagebox
import numpy as np


# =============================================================================
# GUI Helper Functions
# =============================================================================

def toggle_theme():
    """Switch between dark and light appearance modes."""
    if theme_switch.get() == 1:
        ctk.set_appearance_mode("dark")
        mode_var.set("Dark Mode")
    else:
        ctk.set_appearance_mode("light")
        mode_var.set("Light Mode")


def validate_numeric(P):
    """Tkinter validation callback: allows only valid float input or empty string."""
    if P == "":
        return True
    try:
        float(P)
        return True
    except ValueError:
        return False


def validate_inputs(input1, input2, input3):
    """Ensure all three input fields are filled before calculation."""
    if not input1 or not input2 or not input3:
        messagebox.showwarning("Warning", "Please fill in all 3 fields!")
        return False
    return True


# =============================================================================
# Electrochemical Model
# =============================================================================

def Metricas_Electrolizador(T=50, P=30, I=630):
    """
    Compute PEM electrolyzer performance metrics.

    Parameters
    ----------
    T : float
        Operating temperature in °C (default: 50)
    P : float
        Operating pressure in bar (default: 30)
    I : float
        Operating current in A (default: 630)

    Returns
    -------
    dict
        Dictionary with all calculated performance metrics.
    """

    # Convert temperature to Kelvin for thermodynamic equations
    T = T + 273.15

    # Fundamental constants
    R = 8.314   # Universal gas constant [J/(mol·K)]
    F = 96485   # Faraday constant [C/mol]

    # Stack geometry
    N = 85 * 2  # Total number of cells: 85 cells/stack × 2 stacks
    A = 300     # Active membrane area per cell [cm²]
    i = I / A   # Current density [A/cm²]

    # -------------------------------------------------------------------------
    # 1. Nernst (Reversible) Voltage
    # Minimum thermodynamic voltage required for water splitting,
    # corrected for temperature and pressure via the Nernst equation.
    # The P^1.5 term accounts for the stoichiometry: 1 mol H2 + 0.5 mol O2.
    # -------------------------------------------------------------------------
    Delta_Gibbs_0 = 237130  # Standard Gibbs free energy change [J/mol] at 25°C, 101 kPa
    Delta_H_0 = 285830     # Standard enthalpy of reaction [J/mol] at 25°C, 101 kPa
    Delta_S_0 = 163.38     # Standard entropy change [J/(mol·K)] at 25°C, 101 kPa

    Vol_rev = ((Delta_H_0 - T * Delta_S_0) / 2 / F) + (R * T / 2 / F * np.log(P ** 1.5))

    # -------------------------------------------------------------------------
    # 2. Activation Overvoltage (Anode + Cathode)
    # Energy barrier for the electrochemical reaction at each electrode.
    # Uses the Butler-Volmer equation in its arcsinh approximation, valid
    # for both low and high overpotentials.
    # The anode (OER) has much lower exchange current density than the cathode (HER),
    # meaning the anode dominates the activation losses.
    # -------------------------------------------------------------------------

    # Anode: Oxygen Evolution Reaction (OER)
    alpha_an = 1.4          # Charge transfer coefficient (anode)
    ex_cur_den_an = 5e-8    # Exchange current density [A/cm²] — very low for OER on IrO2/RuO2
    V_act_an = (R * T / F / alpha_an) * np.arcsinh(i / 2 / ex_cur_den_an)

    # Cathode: Hydrogen Evolution Reaction (HER)
    alpha_ca = 2            # Charge transfer coefficient (cathode)
    ex_cur_den_ca = 0.5     # Exchange current density [A/cm²] — high for HER on Pt
    V_act_ca = (R * T / F / alpha_ca) * np.arcsinh(i / 2 / ex_cur_den_ca)

    # -------------------------------------------------------------------------
    # 3. Ohmic Overvoltage
    # Voltage loss from ionic resistance in the Nafion membrane.
    # Conductivity model from Springer et al. (1991), depends on
    # water content (lambda) and temperature.
    # -------------------------------------------------------------------------
    lambda_m = 16.8     # Membrane water content [-] (λ = 16.8 at 100% relative humidity)
    t_mem = 0.0175      # Membrane thickness [cm]

    # Nafion membrane proton conductivity [S/cm] — Springer model
    sigma_mem = (0.00514 * lambda_m - 0.00326) * np.exp(1268 * (1 / 303 - 1 / T))
    R_ohm = t_mem / sigma_mem   # Area-specific ionic resistance [Ω·cm²]

    V_ohm = R_ohm * i  # Ohmic overvoltage [V]

    # -------------------------------------------------------------------------
    # 4. Concentration (Mass Transport) Overvoltage
    # At high current densities, reactant depletion at the electrode surface
    # causes additional voltage losses. Modeled with the limiting current approach.
    # Diverges as i → i_max, representing physical transport limits.
    # -------------------------------------------------------------------------
    i_max = 3.5  # Limiting current density [A/cm²]
    V_con = -(R * T / 2 / F) * np.log(1 - i / i_max)

    # -------------------------------------------------------------------------
    # 5. Total Cell Voltage
    # Sum of all voltage components: reversible + all overpotentials
    # -------------------------------------------------------------------------
    V_cell = Vol_rev + V_act_an + V_ohm + V_act_ca + V_con

    # -------------------------------------------------------------------------
    # Performance Metrics
    # -------------------------------------------------------------------------

    # Electrolyzer total voltage and power
    V_ele = V_cell * N          # Total stack voltage [V] (cell voltage × total cells)
    Pot = V_ele * I / 1000      # Total electrical power consumption [kW]

    # Operating capacity as fraction of maximum rated current
    I_max = 900                     # Maximum rated current [A]
    Capacidad = I / I_max           # Capacity fraction [-]

    # Waste heat: difference between actual cell voltage and thermoneutral voltage
    # At V_th, all electrical energy goes into the reaction (zero heat).
    # Above V_th, the excess is dissipated as heat.
    V_th_0 = 1.4812                 # Thermoneutral voltage [V] (ΔH / 2F at standard conditions)
    Q = (V_cell - V_th_0) * I / 1000 * N   # Total heat generation [kW]

    # Hydrogen production rate via Faraday's law
    # m_dot = (M_H2 / 2F) × I × η_F × N_cells, converted to kg/h
    Efi_Faraday = 0.97      # Faraday (current) efficiency [-]
    PM_H2 = 2.016           # Molar mass of H₂ [g/mol]
    rho_H2_N = 0.0899       # H₂ density at normal conditions (0°C, 1 atm) [kg/m³]

    m_dot = PM_H2 / 2 / F * I * Efi_Faraday * N * (3600 / 1000)  # H₂ mass flow [kg/h]
    V_dot = m_dot / rho_H2_N                                       # H₂ volumetric flow [m³N/h]

    # Specific energy consumption
    E_esp_masa = Pot / m_dot    # Energy per unit mass [kWh/kg]
    E_esp_vol = Pot / V_dot     # Energy per unit volume [kWh/m³N]

    # Efficiencies based on heating values of hydrogen
    PCI_H2 = 33.3      # Lower Heating Value (LHV) of H₂ [kWh/kg]
    PCS_H2 = 39.41     # Higher Heating Value (HHV) of H₂ [kWh/kg]

    Efi_term = V_th_0 / V_cell             # Thermodynamic (voltage) efficiency
    Efi_PCS = PCS_H2 / E_esp_masa          # HHV-based efficiency
    Efi_PCI = PCI_H2 / E_esp_masa          # LHV-based efficiency

    # Water consumption: stoichiometric requirement × safety factor (1.2)
    # 8.94 L/kg_H2 is the stoichiometric water need (from 1 mol H2O → 1 mol H2)
    V_dot_agua = m_dot * 8.94 * 1.2

    # Round all results to 2 decimal places for display
    Capacidad = round(Capacidad * 100, 2)
    Pot = round(Pot, 2)
    Q = round(Q, 2)
    m_dot = round(m_dot, 2)
    V_dot = round(V_dot, 2)
    V_dot_agua = round(V_dot_agua, 2)
    E_esp_masa = round(E_esp_masa, 2)
    E_esp_vol = round(E_esp_vol, 2)
    Efi_PCI = round(Efi_PCI * 100, 2)

    parametros = {
        'Capacity (%)': Capacidad,
        'Power (kW)': Pot,
        'Heat Generated (kW)': Q,
        'H2 production rate (kg/h)': m_dot,
        'H2 production rate (m^3N/h)': V_dot,
        'Water Consumption (L/h)': V_dot_agua,
        'Specific Energy Consumption (kWh/kg)': E_esp_masa,
        'Specific Energy consumption (kWh/m^3N)': E_esp_vol,
        'LHV efficiency (%)': Efi_PCI
    }

    return parametros


# =============================================================================
# Display and Clipboard Functions
# =============================================================================

def copy_responses():
    """Copy the results textbox content to the system clipboard."""
    text = output_textbox.get("1.0", ctk.END).strip()
    app.clipboard_clear()
    app.clipboard_append(text)
    messagebox.showinfo("Copied", "Metrics copied to clipboard!")


def display_results(textbox, responses):
    """Write the computed metrics into the read-only textbox."""
    textbox.configure(state="normal")
    textbox.delete("1.0", ctk.END)
    header = "Electrolyzer Metrics:\n"
    content = "\n".join(f"{k}: {v}" for k, v in responses.items())
    textbox.insert("1.0", header + content)
    textbox.configure(state="disabled")


def process_inputs():
    """Read GUI inputs, validate, compute metrics, and display results."""
    input1_text = input1.get().strip()
    input2_text = input2.get().strip()
    input3_text = input3.get().strip()

    if not validate_inputs(input1_text, input2_text, input3_text):
        return

    try:
        T = float(input1_text)
        P = float(input2_text)
        I = float(input3_text)
    except ValueError:
        messagebox.showerror("Error", "Invalid numeric input!")
        return

    parametros = Metricas_Electrolizador(T=T, P=P, I=I)
    display_results(output_textbox, parametros)


# =============================================================================
# GUI Layout — CustomTkinter Application
# =============================================================================

ctk.set_appearance_mode("dark")
app = ctk.CTk()
app.title("Electrolyzer calculator")
app.geometry("500x700")

mode_var = ctk.StringVar(value="Dark Mode")

# Theme toggle switch (dark/light)
theme_switch = ctk.CTkSwitch(app, textvariable=mode_var, command=toggle_theme)
theme_switch.pack(pady=10)
theme_switch.select()  # Start with dark mode on

# --- Input fields with real-time numeric validation ---

label1 = ctk.CTkLabel(app, text="Enter temperature (C)", anchor='w')
label1.pack(pady=5)

input1 = ctk.CTkEntry(app, placeholder_text="Enter temperature", width=350, validate="key", validatecommand=(app.register(validate_numeric), '%P'))
input1.pack(pady=5)

label2 = ctk.CTkLabel(app, text="Enter pressure (bar)", anchor='w')
label2.pack(pady=5)

input2 = ctk.CTkEntry(app, placeholder_text="Enter pressure", width=350, validate="key", validatecommand=(app.register(validate_numeric), '%P'))
input2.pack(pady=5)

label3 = ctk.CTkLabel(app, text="Enter current (A)", anchor='w')
label3.pack(pady=5)

input3 = ctk.CTkEntry(app, placeholder_text="Enter current", width=350, validate="key", validatecommand=(app.register(validate_numeric), '%P'))
input3.pack(pady=5)

# --- Calculate button ---
generate_button = ctk.CTkButton(app, text="Calculate", command=process_inputs, fg_color="#24a0ed", hover_color="#1183ca")
generate_button.pack(pady=20)

# --- Results display (read-only textbox) ---
ctk.CTkLabel(app, text="Results:").pack()
output_textbox = ctk.CTkTextbox(app, width=400, height=250, state="disabled", border_width=2)
output_textbox.pack(pady=10)

# --- Copy to clipboard button ---
copy_button = ctk.CTkButton(app, text="COPY RESPONSES", command=copy_responses, fg_color="#28a745", hover_color="#218838")
copy_button.pack(pady=10)

app.mainloop()
