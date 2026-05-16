import streamlit as st
import numpy as np
import plotly.graph_objects as go
from materials import get_materials_list, get_refractive_index, get_am15g_irradiance
from physics import simulate_system
from plot_utils import plot_spectra, plot_spectra_with_am15g, plot_heatmap
from scipy.constants import e, h, c

# Page Config
st.set_page_config(page_title="1D PhC Simulator v3.0", layout="wide")

st.title("☀️ 1D Photonic Crystal Simulator v3.0")
st.markdown("A premium research tool for Microcavity Solar Cell architectures using the official PyPI `tmm` package.")

# --- SIDEBAR: Global Settings ---
with st.sidebar:
    st.header("Global Settings")
    st.subheader("Wavelength Range")
    w_start = st.number_input("Start (nm)", value=300, step=10)
    w_end = st.number_input("End (nm)", value=1000, step=10)
    w_steps = st.number_input("Steps", value=500, step=50)
    
    st.subheader("Advanced Modes")
    sweep_angles = st.checkbox("Angle of Incidence Sweep (Heatmap)")
    overlay_exp = st.checkbox("Overlay Experimental Data (Figura 3)")
    
    if not sweep_angles:
        angle_inc = st.number_input("Incidence Angle (°)", value=0.0, step=1.0, min_value=0.0, max_value=89.9)
    else:
        angle_inc = 0.0 # Default value, will be overridden during sweep
        
    polarization = st.selectbox("Polarization", ["Unpolarized", "TE", "TM"])
    show_am15g = st.checkbox("Overlay AM1.5G & Calculate Jsc")
    
    st.subheader("Surrounding Mediums")
    materials_list = get_materials_list()
    inc_medium = st.selectbox("Incident Medium", materials_list, index=0)
    subs_medium = st.selectbox("Substrate Medium", materials_list, index=1)

# Generate wavelengths array
wavelengths = np.linspace(w_start, w_end, w_steps)

# --- MAIN AREA: Sandwich Builder ---
st.header("🥪 The Sandwich Builder")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("Stack 1: Front PhC")
    auto_tune_1 = st.checkbox("Auto-Tune Stack 1 to λ₀", key="at1")
    lambda_0_1 = st.number_input("Center Wavelength λ₀ (nm)", value=600.0, step=10.0, key="l1") if auto_tune_1 else None
    
    mat_A = st.selectbox("Material A", materials_list, index=2, key="ma")
    if mat_A == "User Defined (Constant)":
        nA_val = st.number_input("n for A", value=3.83, format="%.3f", key="na")
        kA_val = st.number_input("k for A", value=0.0, format="%.3f", key="ka")
    else:
        nA_val, kA_val = 1.0, 0.0
        
    if not auto_tune_1:
        d_A = st.number_input("Thickness A (nm)", value=50.0, step=1.0, key="da")
    
    mat_B = st.selectbox("Material B", materials_list, index=3, key="mb")
    if mat_B == "User Defined (Constant)":
        nB_val = st.number_input("n for B", value=1.81, format="%.3f", key="nb")
        kB_val = st.number_input("k for B", value=0.0, format="%.3f", key="kb")
    else:
        nB_val, kB_val = 1.0, 0.0
        
    if not auto_tune_1:
        d_B = st.number_input("Thickness B (nm)", value=100.0, step=1.0, key="db")
        
    pairs_1 = st.number_input("Number of Pairs", value=3, min_value=0, step=1, key="p1")

with col2:
    st.subheader("Active Layer")
    st.markdown("The Microcavity/Absorber")
    mat_active = st.selectbox("Absorbing Material", materials_list, index=4, key="mact")
    if mat_active == "User Defined (Constant)":
        nact_val = st.number_input("n for Active", value=3.83, format="%.3f", key="nact")
        kact_val = st.number_input("k for Active", value=0.0, format="%.3f", key="kact")
    else:
        nact_val, kact_val = 1.0, 0.0
        
    d_active = st.number_input("Thickness (nm)", value=0.0, step=1.0, key="dact", help="Set to 0 to test standalone mirrors.")

with col3:
    st.subheader("Stack 2: Back PhC")
    auto_tune_2 = st.checkbox("Auto-Tune Stack 2 to λ₀", key="at2")
    lambda_0_2 = st.number_input("Center Wavelength λ₀ (nm)", value=800.0, step=10.0, key="l2") if auto_tune_2 else None
    
    mat_C = st.selectbox("Material C", materials_list, index=2, key="mc")
    if mat_C == "User Defined (Constant)":
        nC_val = st.number_input("n for C", value=3.83, format="%.3f", key="nc")
        kC_val = st.number_input("k for C", value=0.0, format="%.3f", key="kc")
    else:
        nC_val, kC_val = 1.0, 0.0
        
    if not auto_tune_2:
        d_C = st.number_input("Thickness C (nm)", value=70.0, step=1.0, key="dc")
        
    mat_D = st.selectbox("Material D", materials_list, index=3, key="md")
    if mat_D == "User Defined (Constant)":
        nD_val = st.number_input("n for D", value=1.81, format="%.3f", key="nd")
        kD_val = st.number_input("k for D", value=0.0, format="%.3f", key="kd")
    else:
        nD_val, kD_val = 1.0, 0.0
        
    if not auto_tune_2:
        d_D = st.number_input("Thickness D (nm)", value=140.0, step=1.0, key="dd")
        
    pairs_2 = st.number_input("Number of Pairs", value=5, min_value=0, step=1, key="p2")

# --- SIMULATION LOGIC ---

st.divider()

if st.button("🚀 Run Simulation", use_container_width=True, type="primary"):
    with st.spinner("Calculating Transfer Matrices..."):
        # Helper to handle constant materials
        def get_n_array(mat_name, lam_arr, const_n, const_k):
            if mat_name == "User Defined (Constant)":
                return np.full_like(lam_arr, const_n + 1j * const_k, dtype=complex)
            else:
                return get_refractive_index(mat_name, lam_arr)

        # Pre-compute materials for wavelength array
        n_inc_arr = get_refractive_index(inc_medium, wavelengths)
        n_subs_arr = get_refractive_index(subs_medium, wavelengths)
        
        # Build layer arrays
        layers_n = []
        layers_d = []
        
        # Stack 1
        nA_arr = get_n_array(mat_A, wavelengths, nA_val, kA_val)
        nB_arr = get_n_array(mat_B, wavelengths, nB_val, kB_val)
        
        if auto_tune_1:
            # Evaluate n at lambda_0 to find quarter wave thickness
            nA_center = np.real(get_n_array(mat_A, np.array([lambda_0_1]), nA_val, kA_val)[0])
            nB_center = np.real(get_n_array(mat_B, np.array([lambda_0_1]), nB_val, kB_val)[0])
            d_A = lambda_0_1 / (4.0 * nA_center)
            d_B = lambda_0_1 / (4.0 * nB_center)
            
        for _ in range(pairs_1):
            layers_n.append(nA_arr)
            layers_d.append(d_A)
            layers_n.append(nB_arr)
            layers_d.append(d_B)
            
        # Active Layer
        if d_active > 0:
            n_act_arr = get_n_array(mat_active, wavelengths, nact_val, kact_val)
            layers_n.append(n_act_arr)
            layers_d.append(d_active)
            
        # Stack 2
        nC_arr = get_n_array(mat_C, wavelengths, nC_val, kC_val)
        nD_arr = get_n_array(mat_D, wavelengths, nD_val, kD_val)
        
        if auto_tune_2:
            nC_center = np.real(get_n_array(mat_C, np.array([lambda_0_2]), nC_val, kC_val)[0])
            nD_center = np.real(get_n_array(mat_D, np.array([lambda_0_2]), nD_val, kD_val)[0])
            d_C = lambda_0_2 / (4.0 * nC_center)
            d_D = lambda_0_2 / (4.0 * nD_center)
            
        for _ in range(pairs_2):
            layers_n.append(nC_arr)
            layers_d.append(d_C)
            layers_n.append(nD_arr)
            layers_d.append(d_D)
            
        # Ensure we have layers
        if len(layers_n) == 0:
            st.error("No layers defined. Please set at least 1 pair or an active layer thickness > 0.")
            st.stop()
            
        if not sweep_angles:
            # Single Angle Calculation
            R, T, A = simulate_system(wavelengths, angle_inc, polarization, n_inc_arr, n_subs_arr, layers_n, layers_d)
            
            # Show Metrics
            st.subheader("📊 Results")
            if show_am15g:
                am15g = get_am15g_irradiance(wavelengths)
                
                # Jsc = integral( e/(hc) * lambda * A(lambda) * I_am15g(lambda) d_lambda )
                lam_m = wavelengths * 1e-9
                E_photon = (h * c) / lam_m
                photon_flux = am15g / E_photon
                integrand = e * photon_flux * A
                
                # Integrate using trapezoidal rule over nm
                Jsc_Am2 = np.trapz(integrand, wavelengths)
                Jsc_mA_cm2 = Jsc_Am2 / 10.0 # Convert A/m^2 to mA/cm^2
                
                st.metric("Theoretical Max Jsc", f"{Jsc_mA_cm2:.2f} mA/cm²")
                
                fig = plot_spectra_with_am15g(wavelengths, R, T, A, am15g)
            else:
                fig = plot_spectra(wavelengths, R, T, A)
                
            if overlay_exp:
                try:
                    exp_data = np.loadtxt(r"c:\repositories\photoniccrystal1dsimulator-app\v1.0\input\input_krc\1.3109781 - Figura 3.txt")
                    fig.add_trace(go.Scatter(x=exp_data[:, 0], y=exp_data[:, 1], mode='lines', name='Experimental (Figura 3)', line=dict(color='black', dash='dash', width=2)))
                except Exception as e:
                    st.error(f"Could not load experimental data: {e}")

            st.plotly_chart(fig, use_container_width=True)
            
        else:
            # Angle of Incidence Sweep
            st.subheader("🔥 Angle of Incidence Sweep")
            angles = np.linspace(0, 89, 90)
            R_matrix = np.zeros((len(angles), len(wavelengths)))
            
            progress_bar = st.progress(0)
            for i, ang in enumerate(angles):
                R, _, _ = simulate_system(wavelengths, ang, polarization, n_inc_arr, n_subs_arr, layers_n, layers_d)
                R_matrix[i, :] = R
                progress_bar.progress((i + 1) / len(angles))
                
            fig = plot_heatmap(wavelengths, angles, R_matrix, title=f"Reflectance Heatmap ({polarization})")
            st.plotly_chart(fig, use_container_width=True)
