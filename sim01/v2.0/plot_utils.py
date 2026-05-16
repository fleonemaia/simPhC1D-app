import plotly.graph_objects as go
import plotly.express as px

def plot_spectra(wavelengths, R, T, A, title="Optical Spectra"):
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(x=wavelengths, y=R, mode='lines', name='Reflectance (R)', line=dict(color='blue', width=2)))
    fig.add_trace(go.Scatter(x=wavelengths, y=T, mode='lines', name='Transmittance (T)', line=dict(color='red', width=2)))
    fig.add_trace(go.Scatter(x=wavelengths, y=A, mode='lines', name='Absorption (A)', line=dict(color='green', width=2)))
    
    fig.update_layout(
        title=title,
        xaxis_title="Wavelength (nm)",
        yaxis_title="Intensity",
        yaxis=dict(range=[0, 1.05]),
        template="plotly_white",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    return fig

def plot_spectra_with_am15g(wavelengths, R, T, A, am15g_irradiance):
    from plotly.subplots import make_subplots
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(go.Scatter(x=wavelengths, y=R, mode='lines', name='Reflectance (R)', line=dict(color='blue', width=2)), secondary_y=False)
    fig.add_trace(go.Scatter(x=wavelengths, y=T, mode='lines', name='Transmittance (T)', line=dict(color='red', width=2)), secondary_y=False)
    fig.add_trace(go.Scatter(x=wavelengths, y=A, mode='lines', name='Absorption (A)', line=dict(color='green', width=2)), secondary_y=False)
    
    # Add AM1.5G on secondary axis
    fig.add_trace(go.Scatter(x=wavelengths, y=am15g_irradiance, mode='lines', name='AM1.5G', 
                             fill='tozeroy', line=dict(color='orange', width=1, dash='dot'), opacity=0.3), secondary_y=True)
    
    fig.update_layout(
        title="Optical Spectra with AM1.5G Overlay",
        xaxis_title="Wavelength (nm)",
        template="plotly_white",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    fig.update_yaxes(title_text="Intensity (R, T, A)", range=[0, 1.05], secondary_y=False)
    fig.update_yaxes(title_text="AM1.5G Irradiance (W/m²/nm)", secondary_y=True)
    
    return fig

def plot_heatmap(wavelengths, angles, matrix, title="Angle of Incidence Sweep"):
    fig = go.Figure(data=go.Heatmap(
        z=matrix,
        x=wavelengths,
        y=angles,
        colorscale='Viridis',
        zmin=0, zmax=1
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Wavelength (nm)",
        yaxis_title="Angle of Incidence (°)",
        template="plotly_white"
    )
    return fig
