# PEM Electrolyzer Metrics

Desktop calculator that simulates the electrochemical performance of a PEM (Proton Exchange Membrane) water electrolyzer. Built with Python and CustomTkinter.

## Overview

PEM electrolysis splits water into hydrogen and oxygen using electricity. This tool models a complete PEM electrolyzer stack and calculates key performance metrics from three user-defined operating conditions:

- **Temperature** (°C)
- **Pressure** (bar)
- **Current** (A)

## Screenshots

The application runs as a GUI with dark/light theme toggle:

- Enter the three operating parameters
- Click **Calculate** to get all metrics
- Click **Copy Responses** to copy results to clipboard

## Electrochemical Model

The simulation follows a semi-empirical approach, computing each voltage component of the cell individually and combining them into the total cell voltage.

### 1. Nernst (Reversible) Voltage

The thermodynamic minimum voltage required to split water, adjusted for temperature and pressure:

$$V_{rev} = \frac{\Delta H_0 - T \cdot \Delta S_0}{2F} + \frac{RT}{2F} \ln(P^{1.5})$$

Where:
- ΔH₀ = 285,830 J/mol (enthalpy of reaction at standard conditions)
- ΔS₀ = 163.38 J/(mol·K) (entropy change at standard conditions)
- F = 96,485 C/mol (Faraday constant)
- R = 8.314 J/(mol·K) (universal gas constant)

### 2. Activation Overvoltage

Energy barrier that must be overcome to initiate the electrochemical reaction at each electrode. Modeled with the Butler-Volmer equation (hyperbolic sine approximation):

**Anode:**
$$V_{act,an} = \frac{RT}{\alpha_{an} \cdot F} \cdot \text{arcsinh}\left(\frac{i}{2 \cdot i_{0,an}}\right)$$

- α_an = 1.4 (charge transfer coefficient)
- i₀,an = 5×10⁻⁸ A/cm² (exchange current density)

**Cathode:**
$$V_{act,ca} = \frac{RT}{\alpha_{ca} \cdot F} \cdot \text{arcsinh}\left(\frac{i}{2 \cdot i_{0,ca}}\right)$$

- α_ca = 2.0 (charge transfer coefficient)
- i₀,ca = 0.5 A/cm² (exchange current density)

### 3. Ohmic Overvoltage

Resistance to ion transport through the Nafion membrane:

$$V_{ohm} = R_{ohm} \cdot i = \frac{t_{mem}}{\sigma_{mem}} \cdot i$$

Membrane conductivity (σ_mem) depends on temperature and water content (λ = 16.8 for 100% relative humidity):

$$\sigma_{mem} = (0.00514 \cdot \lambda - 0.00326) \cdot \exp\left(1268 \cdot \left(\frac{1}{303} - \frac{1}{T}\right)\right)$$

- Membrane thickness: 0.0175 cm

### 4. Concentration Overvoltage

Voltage loss due to mass transport limitations at high current densities:

$$V_{con} = -\frac{RT}{2F} \cdot \ln\left(1 - \frac{i}{i_{max}}\right)$$

- i_max = 3.5 A/cm² (limiting current density)

### 5. Total Cell Voltage

$$V_{cell} = V_{rev} + V_{act,an} + V_{act,ca} + V_{ohm} + V_{con}$$

## Output Metrics

| Metric | Unit | Description |
|--------|------|-------------|
| Capacity | % | Operating current as percentage of maximum (900 A) |
| Power | kW | Total electrical power consumed (V_cell × N_cells × I) |
| Heat Generated | kW | Waste heat based on thermoneutral voltage (V_th = 1.4812 V) |
| H₂ Production Rate | kg/h | Mass flow rate of hydrogen produced |
| H₂ Production Rate | m³N/h | Volumetric flow rate at normal conditions (ρ_H₂ = 0.0899 kg/m³) |
| Water Consumption | L/h | Water intake (stoichiometric × 1.2 safety factor) |
| Specific Energy Consumption | kWh/kg | Energy per unit mass of H₂ |
| Specific Energy Consumption | kWh/m³N | Energy per unit volume of H₂ |
| LHV Efficiency | % | Efficiency based on Lower Heating Value of H₂ (33.3 kWh/kg) |

## Stack Configuration

The model simulates the following electrolyzer configuration:

| Parameter | Value |
|-----------|-------|
| Cells per stack | 85 |
| Number of stacks | 2 |
| Total cells | 170 |
| Active area per cell | 300 cm² |
| Maximum current | 900 A |
| Faraday efficiency | 97% |
| Thermoneutral voltage | 1.4812 V |

## Requirements

- Python 3.8+
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)
- NumPy

```bash
pip install customtkinter numpy
```

## Usage

### Running from source

```bash
python Electrolizador.py
```

### Windows executable

A standalone `.exe` is included, built with PyInstaller (single-file, no console window, `hydrogen.ico` as icon). To rebuild:

```bash
pyinstaller Electrolizador.spec
```

## Project Structure

```
├── Electrolizador.py     # Main application (GUI + electrochemical model)
├── Electrolizador.exe    # Pre-built Windows executable
├── Electrolizador.spec   # PyInstaller build configuration
├── hydrogen.ico          # Application icon (Windows)
└── README.md
```

## Contributors

- **[Juan Felipe Vásquez Uribe](https://github.com/jfelipevasquez)** — Electrochemical model and calculations
- **[Felipe Zanoni da Rosa](https://github.com/fezarosa-dev)** — Software development and GUI implementation

## References

- Nafion membrane conductivity model: Springer, T.E., Zawodzinski, T.A., Gottesfeld, S. (1991). *Polymer Electrolyte Fuel Cell Model*. Journal of The Electrochemical Society.
- PEM electrolysis fundamentals: Carmo, M., Fritz, D.L., Mergel, J., Stolten, D. (2013). *A comprehensive review on PEM water electrolysis*. International Journal of Hydrogen Energy.
