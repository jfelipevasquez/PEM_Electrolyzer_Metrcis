# PEM Electrolyzer Metrics

Desktop calculator for PEM electrolyzer performance metrics built with Python and CustomTkinter.

## What it does

Given three operating parameters — **temperature (°C)**, **pressure (bar)**, and **current (A)** — it computes:

| Metric | Unit |
|--------|------|
| Capacity | % |
| Power | kW |
| Heat Generated | kW |
| H₂ Production Rate | kg/h, m³N/h |
| Water Consumption | L/h |
| Specific Energy Consumption | kWh/kg, kWh/m³N |
| LHV Efficiency | % |

The electrochemical model accounts for Nernst voltage, activation overpotentials (anode + cathode), ohmic losses through the Nafion membrane, and concentration overvoltage.

## Requirements

- Python 3.8+
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)
- NumPy

```bash
pip install customtkinter numpy
```

## Usage

```bash
python Electrolizador.py
```

A standalone Windows executable (`Electrolizador.exe`) is also included.

## Stack Configuration

Default configuration modeled in the code:

- **Cells per stack:** 85 × 2 stacks
- **Activation area:** 300 cm²
- **Membrane thickness:** 0.0175 cm (Nafion, λ = 16.8)
- **Faraday efficiency:** 97%
- **Max current density:** 3.5 A/cm²
