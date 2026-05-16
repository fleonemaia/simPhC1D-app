import numpy as np
import tmm

def compute_tmm(wavelengths_nm, theta_inc_deg, polarization, n_inc, n_subs, layers_n_complex, layers_d_nm):
    """
    Computes the Reflectance, Transmittance, and Absorption using the Steven Byrnes `tmm` package.
    
    Parameters:
    - wavelengths_nm: Array of wavelengths in nanometers.
    - theta_inc_deg: Incident angle in degrees.
    - polarization: 'TE' (s-pol) or 'TM' (p-pol).
    - n_inc: Complex refractive index array for the incident medium.
    - n_subs: Complex refractive index array for the substrate medium.
    - layers_n_complex: List of complex refractive index arrays for each layer.
    - layers_d_nm: List of thicknesses in nanometers for each layer.
    
    Returns:
    - R: Reflectance array.
    - T: Transmittance array.
    - A: Absorption array.
    """
    num_wavelengths = len(wavelengths_nm)
    
    R = np.zeros(num_wavelengths)
    T = np.zeros(num_wavelengths)
    
    # Map our polarization strings to tmm package strings ('s' or 'p')
    if polarization == 'TE':
        pol = 's'
    elif polarization == 'TM':
        pol = 'p'
    else:
        raise ValueError("Invalid polarization. Choose 'TE' or 'TM'.")
        
    theta_inc_rad = np.radians(theta_inc_deg)
    
    # In tmm package, the first and last thicknesses MUST be infinity (for the incident and substrate bounding mediums)
    d_list = [np.inf] + layers_d_nm + [np.inf]
    
    for i, lam in enumerate(wavelengths_nm):
        # Gather the refractive index at this specific wavelength for all media and layers
        n_list = [n_inc[i]] + [layer_n[i] for layer_n in layers_n_complex] + [n_subs[i]]
        
        # Use the coh_tmm function from the official tmm package
        res = tmm.coh_tmm(pol, n_list, d_list, theta_inc_rad, lam)
        
        R[i] = res['R']
        T[i] = res['T']

    # Absorption is exactly what is neither reflected nor transmitted
    A = 1.0 - R - T
    
    # Clip small numerical floating-point errors
    R = np.clip(R, 0, 1)
    T = np.clip(T, 0, 1)
    A = np.clip(A, 0, 1)

    return R, T, A

def simulate_system(wavelengths_nm, theta_inc_deg, polarization, n_inc, n_subs, layers_n_complex, layers_d_nm):
    """
    Handles unpolarized light by averaging TE and TM.
    """
    if polarization == 'Unpolarized':
        R_te, T_te, A_te = compute_tmm(wavelengths_nm, theta_inc_deg, 'TE', n_inc, n_subs, layers_n_complex, layers_d_nm)
        R_tm, T_tm, A_tm = compute_tmm(wavelengths_nm, theta_inc_deg, 'TM', n_inc, n_subs, layers_n_complex, layers_d_nm)
        
        R = (R_te + R_tm) / 2.0
        T = (T_te + T_tm) / 2.0
        A = (A_te + A_tm) / 2.0
        return R, T, A
    else:
        return compute_tmm(wavelengths_nm, theta_inc_deg, polarization, n_inc, n_subs, layers_n_complex, layers_d_nm)
