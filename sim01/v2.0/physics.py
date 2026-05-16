import numpy as np

def compute_tmm(wavelengths_nm, theta_inc_deg, polarization, n_inc, n_subs, layers_n_complex, layers_d_nm):
    """
    Computes the Reflectance, Transmittance, and Absorption using the Transfer Matrix Method.
    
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
    num_layers = len(layers_n_complex)
    
    R = np.zeros(num_wavelengths)
    T = np.zeros(num_wavelengths)
    
    theta_inc = np.radians(theta_inc_deg)
    
    for i, lam in enumerate(wavelengths_nm):
        n0 = n_inc[i]
        ns = n_subs[i]
        
        # Snell's Law invariant: n0 * sin(theta_inc) = n * sin(theta)
        # We can find the angle in each layer using this invariant.
        # However, for complex media, the angle becomes complex.
        # We use kx = (2*pi/lam) * n0 * sin(theta_inc)
        
        snell_invariant = n0 * np.sin(theta_inc)
        
        def get_admittance(n, snell_inv):
            # cos_theta = sqrt(1 - (snell_inv / n)^2)
            # Make sure to handle the complex square root correctly
            cos_theta = np.sqrt(1.0 - (snell_inv / n)**2 + 0j)
            
            if polarization == 'TE':
                return n * cos_theta
            elif polarization == 'TM':
                return n / cos_theta
            else:
                raise ValueError("Invalid polarization. Choose 'TE' or 'TM'.")

        def get_kz(n, snell_inv):
            cos_theta = np.sqrt(1.0 - (snell_inv / n)**2 + 0j)
            return (2 * np.pi / lam) * n * cos_theta

        # Dynamical matrices
        eta_inc = get_admittance(n0, snell_invariant)
        eta_subs = get_admittance(ns, snell_invariant)
        
        D_inc = np.array([
            [1.0, 1.0],
            [eta_inc, -eta_inc]
        ], dtype=complex)
        
        D_subs = np.array([
            [1.0, 1.0],
            [eta_subs, -eta_subs]
        ], dtype=complex)
        
        # Inverse of D_inc
        det_D_inc = -2.0 * eta_inc
        D_inc_inv = np.array([
            [-eta_inc, -1.0],
            [-eta_inc, 1.0]
        ], dtype=complex) / det_D_inc
        
        # Total transfer matrix M_total = D_inc_inv * M_1 * M_2 * ... * M_N * D_subs
        # M_i = D_i * P_i * D_i_inv
        
        M_total = np.eye(2, dtype=complex)
        
        for j in range(num_layers):
            n_layer = layers_n_complex[j][i]
            d_layer = layers_d_nm[j]
            
            eta_layer = get_admittance(n_layer, snell_invariant)
            kz_layer = get_kz(n_layer, snell_invariant)
            phi = kz_layer * d_layer
            
            # Layer dynamical matrix
            D_j = np.array([
                [1.0, 1.0],
                [eta_layer, -eta_layer]
            ], dtype=complex)
            
            # Inverse of D_j
            D_j_inv = np.array([
                [-eta_layer, -1.0],
                [-eta_layer, 1.0]
            ], dtype=complex) / (-2.0 * eta_layer)
            
            # Propagation matrix
            P_j = np.array([
                [np.exp(1j * phi), 0.0],
                [0.0, np.exp(-1j * phi)]
            ], dtype=complex)
            
            # Layer characteristic matrix M_j = D_j * P_j * D_j_inv
            M_j = D_j @ P_j @ D_j_inv
            
            # Accumulate
            M_total = M_total @ M_j
            
        # Finally multiply by D_subs and from the left by D_inc_inv
        M_system = D_inc_inv @ M_total @ D_subs
        
        # Reflection coefficient r = M_system[1,0] / M_system[0,0]
        # Transmission coefficient t = 1 / M_system[0,0]
        
        M11 = M_system[0, 0]
        M21 = M_system[1, 0]
        
        r = M21 / M11
        t = 1.0 / M11
        
        R[i] = np.abs(r)**2
        
        # Transmittance formula accounts for admittance differences:
        # T = (Re(eta_subs) / Re(eta_inc)) * |t|^2
        T[i] = (np.real(eta_subs) / np.real(eta_inc)) * np.abs(t)**2

    A = 1.0 - R - T
    
    # Clip small numerical errors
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
