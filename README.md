# 1D Photonic Crystal Simulator (simPhC1D)

This repository contains a mathematical tool designed for the optimization and simulation of 1D Photonic Crystal (1D-PhC) layers in solar cell architectures. The software computes critical optical properties—specifically transmittance, reflectance, and absorption spectra—by simulating the propagation of electromagnetic waves through alternating layers of dielectric materials.

## Features

- **Optical Response Calculation**: Uses the Transfer Matrix Method (TMM) to evaluate transmittance, reflectance, and absorption.
- **Customizable Multi-Layer Architectures**: Configurable refractive indices, layer thicknesses, and optical defects.
- **Quarter-Wave & Defect Modeling**: Support for Bragg reflectors, periodic structures, and microcavity formations.
- **Polarization and Incidence Angle**: Allows modeling for transverse electric (TE) and transverse magnetic (TM) polarizations at varying angles of incidence.

## Architecture

The simulator is built with a modular structure to separate the UI, physics logic, and data visualization:
- `sim/physics.py`: Implementation of the Transfer Matrix Method (TMM) to resolve boundary conditions and compute field propagation.
- `sim/materials.py`: Optical property definitions and parameter management.
- `sim/plot_utils.py`: Plotly integration for data visualization.
- `sim/app.py`: Streamlit-based web interface to drive the simulation and visualize results interactively.

## Conceptual Background

The software acts as a design tool for the specialized front and rear PhC structures of advanced thin-film solar cells, allowing researchers to optimize:
- Selective transmission and thermal management (IR rejection).
- Photonic band edge effects (slow light generation).
- Fabry-Perot microcavity resonance (light trapping and recycling).

For an in-depth scientific explanation of the modeled phenomena, refer to `optical_propagation_in_PhC1D_solar_cells.md` and the `overview.md` file in the root.

## Requirements

- Python 3.x
- `numpy`
- `pandas`
- `plotly`
- `streamlit`
- `scipy`
- `tmm`

To install the necessary dependencies, run:
```bash
pip install -r sim/requirements.txt
```

## Usage

To launch the simulator interface, execute:
```bash
streamlit run sim/app.py
```
