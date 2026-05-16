import numpy as np
from scipy.interpolate import interp1d

# Small dataset for Amorphous Silicon (a-Si) - Wavelength (nm), n, k
# Based on common values in the visible/near-IR
A_SI_DATA = np.array([
    [300, 3.20, 2.80], [400, 4.40, 2.50], [500, 4.60, 0.80],
    [600, 4.20, 0.15], [700, 3.80, 0.03], [800, 3.65, 0.01],
    [900, 3.60, 0.0], [1000, 3.55, 0.0], [1500, 3.48, 0.0],
    [2000, 3.45, 0.0]
])

# Small dataset for Cadmium Sulfide (CdS)
CDS_DATA = np.array([
    [300, 2.60, 0.60], [400, 2.65, 0.80], [500, 2.50, 0.10],
    [600, 2.40, 0.0], [700, 2.35, 0.0], [800, 2.32, 0.0],
    [900, 2.30, 0.0], [1000, 2.29, 0.0], [1500, 2.27, 0.0],
    [2000, 2.26, 0.0]
])

# Small dataset for AM1.5G (Wavelength in nm, Irradiance in W/m^2/nm)
# Simplified AM1.5G reference
AM15G_DATA = np.array([
    [300, 0.5], [400, 0.9], [500, 1.5], [600, 1.4],
    [700, 1.3], [800, 1.1], [900, 0.9], [1000, 0.7],
    [1100, 0.6], [1200, 0.4], [1500, 0.2], [2000, 0.05],
    [2500, 0.02]
])

# Create interpolators
a_si_n_interp = interp1d(A_SI_DATA[:, 0], A_SI_DATA[:, 1], kind='cubic', bounds_error=False, fill_value=(A_SI_DATA[0, 1], A_SI_DATA[-1, 1]))
a_si_k_interp = interp1d(A_SI_DATA[:, 0], A_SI_DATA[:, 2], kind='cubic', bounds_error=False, fill_value=(A_SI_DATA[0, 2], 0.0))

cds_n_interp = interp1d(CDS_DATA[:, 0], CDS_DATA[:, 1], kind='cubic', bounds_error=False, fill_value=(CDS_DATA[0, 1], CDS_DATA[-1, 1]))
cds_k_interp = interp1d(CDS_DATA[:, 0], CDS_DATA[:, 2], kind='cubic', bounds_error=False, fill_value=(CDS_DATA[0, 2], 0.0))

am15g_interp = interp1d(AM15G_DATA[:, 0], AM15G_DATA[:, 1], kind='cubic', bounds_error=False, fill_value=0.0)


def sellmeier_sio2(lam_nm):
    """Calculates n for SiO2 using Sellmeier equation. lam_nm in nm."""
    lam_um = lam_nm / 1000.0
    n2 = 1.0 + (0.6961663 * lam_um**2) / (lam_um**2 - 0.0684043**2) + \
               (0.4079426 * lam_um**2) / (lam_um**2 - 0.1162414**2) + \
               (0.8974794 * lam_um**2) / (lam_um**2 - 9.896161**2)
    return np.sqrt(np.maximum(n2, 1.0))

def sellmeier_tio2(lam_nm):
    """Calculates n for TiO2 using Sellmeier equation. lam_nm in nm."""
    lam_um = lam_nm / 1000.0
    n2 = 1.0 + (1.4949068 * lam_um**2) / (lam_um**2 - 0.019114**2) + \
               (1.1444104 * lam_um**2) / (lam_um**2 - 0.244302**2) + \
               (1.3289053 * lam_um**2) / (lam_um**2 - 0.840742**2)
    return np.sqrt(np.maximum(n2, 1.0))


MATERIAL_DICT = {
    "Air / Vacuum": lambda lam: 1.0 + 0.0j,
    "Glass (BK7)": lambda lam: 1.5 + 0.0j,  # simplified
    "SiO2 (Silicon Dioxide)": lambda lam: sellmeier_sio2(lam) + 0.0j,
    "TiO2 (Titanium Dioxide)": lambda lam: sellmeier_tio2(lam) + 0.0j,
    "a-Si (Amorphous Silicon)": lambda lam: a_si_n_interp(lam) + 1j * a_si_k_interp(lam),
    "CdS (Cadmium Sulfide)": lambda lam: cds_n_interp(lam) + 1j * cds_k_interp(lam),
    "User Defined (Constant)": lambda lam: 1.0 + 0.0j # Placeholder, handled in app.py
}

def get_materials_list():
    return list(MATERIAL_DICT.keys())

def get_refractive_index(material_name, wavelength_nm):
    """
    Returns the complex refractive index for a given material and wavelength.
    """
    if material_name in MATERIAL_DICT:
        # Evaluate for single float or numpy array
        if isinstance(wavelength_nm, np.ndarray):
            return np.array([MATERIAL_DICT[material_name](w) for w in wavelength_nm])
        else:
            return MATERIAL_DICT[material_name](wavelength_nm)
    # Default to 1.0 if not found
    return 1.0 + 0.0j

def get_am15g_irradiance(wavelength_nm):
    """
    Returns the AM1.5G solar irradiance (W/m^2/nm) at the given wavelength.
    """
    if isinstance(wavelength_nm, np.ndarray):
        irradiance = am15g_interp(wavelength_nm)
        irradiance[irradiance < 0] = 0.0
        return irradiance
    else:
        val = am15g_interp(wavelength_nm)
        return val if val > 0 else 0.0
