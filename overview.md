# Project Overview

The 1D Photonic Crystal (1D-PhC) Simulator is a robust computational tool for the analysis and design of multilayer thin-film structures, with a primary application in the optimization of advanced solar cell devices. 

By taking advantage of optical phenomena at the sub-wavelength scale, this simulator aids in designing structures that maximize solar energy conversion efficiency through enhanced light-matter interaction.

## Core Physical Model

The numerical core of the simulator is based on the **Transfer Matrix Method (TMM)**. By discretizing the simulated environment into discrete, isotropic, and homogeneous layers, the application tracks the propagation of an incident electromagnetic wave through the stratified medium. 

Users configure the optical parameters of the incident medium, the alternating stack (comprising the periodic 1D-PhC), potential defect layers, and the terminating substrate. 

For a given wavelength range, angle of incidence, and polarization state, the simulator resolves the boundary conditions at each dielectric interface. It subsequently extracts the complex reflection and transmission coefficients, yielding the total macroscopic Reflectance (R), Transmittance (T), and Absorption (A) spectra.

## Application to Solar Cell Design

The design of highly efficient thin-film photovoltaics necessitates precise management of the incident solar spectrum. The simulator enables the engineering of two critical components:

1. **Selective Front-Surface Filters**: Designing bandgaps that reflect parasitic sub-bandgap infrared radiation (preventing thermal degradation) while maximizing the transmission of the useful visible spectrum. Furthermore, by tuning the structures to operate near the photonic band edge, the group velocity of the transmitted light can be drastically reduced (the "Slow Light" regime), thereby increasing the effective optical path length within the active layer.
2. **Distributed Bragg Reflectors (DBR)**: Engineering rear-surface periodic structures to act as highly reflective mirrors for unabsorbed near-infrared photons. Coupled with the front filter, this establishes a Fabry-Perot microcavity, effectively trapping photons and forcing multiple passes through the active semiconductor to maximize absorption probability.

## Codebase Architecture

The application is highly modularized for maintainability and scientific rigor:
- `sim/physics.py`: Contains the rigorous TMM formalism, handling phase shifts, propagation matrices, and complex linear algebra operations.
- `sim/materials.py`: Manages the definitions of physical geometries and wavelength-dependent refractive indices.
- `sim/plot_utils.py`: Offers specialized visualization routines for interpreting the resulting R, T, and A spectra.
- `sim/app.py`: The entry point, providing an accessible web-based interface to configure the simulation space and initialize the TMM routines.
