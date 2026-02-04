import numpy as np
import matplotlib.pyplot as plt

# --- 1. PHYSICAL CONSTANTS (Delhi Conditions) ---
T_summer = 45 + 273.15  # 45 degrees Celsius in Kelvin
T_winter = 15 + 273.15  # 15 degrees Celsius in Kelvin
P_atm = 101325          # Atmospheric Pressure (Pa)
rho_p = 2000            # Density of dust particle (kg/m3) - approx for silica/cement
rho_water = 1000        # Density of water droplet (kg/m3)
d_droplet = 50e-6       # Water Droplet diameter (50 microns) - Standard Mist Cannon
U_rel = 10              # Relative velocity between droplet and air (m/s)

# --- 2. SUTHERLAND'S LAW (Viscosity vs Temp) ---
# Calculates how "thick" the air is based on Temperature
def get_viscosity(T):
    mu_0 = 1.716e-5 # Ref viscosity
    T_0 = 273.15
    S = 110.4       # Sutherland constant for air
    mu = mu_0 * ((T/T_0)**1.5) * ((T_0 + S)/(T + S))
    return mu

# --- 3. STOKES NUMBER CALCULATION ---
# Stk = (Density * Diameter^2 * Velocity) / (18 * Viscosity * DropletSize)
def calculate_stk(d_particle, T):
    mu_g = get_viscosity(T)
    # Cunningham Correction Factor (Cc) - simplified approx for >1 micron
    Cc = 1 + (2 * 6.6e-8 / d_particle) * (1.257 + 0.4 * np.exp(-1.1 * d_particle / 6.6e-8))
    
    stk = (rho_p * (d_particle**2) * Cc * U_rel) / (18 * mu_g * d_droplet)
    return stk

# --- 4. COLLECTION EFFICIENCY MODEL ---
# Theoretical efficiency based on Stokes number (Standard inertial impaction curve)
def get_efficiency(stk):
    # This is a standard S-curve approximation for inertial impaction
    eff = (stk**2) / ((stk**2) + 0.5)
    return eff * 100 # Convert to percentage

# --- 5. SIMULATION RANGES ---
# Particle sizes from 0.1 micron (PM0.1) to 20 microns (Agglomerated Clump)
particle_sizes = np.logspace(-7, -4.7, 100) # 0.1um to 20um
sizes_microns = particle_sizes * 1e6

# Calculate for Summer and Winter
eff_summer = [get_efficiency(calculate_stk(dp, T_summer)) for dp in particle_sizes]
eff_winter = [get_efficiency(calculate_stk(dp, T_winter)) for dp in particle_sizes]

# --- 6. PLOTTING THE "PROOF" ---
plt.figure(figsize=(10, 6))

# Plot Efficiency Curves
plt.semilogx(sizes_microns, eff_summer, label=f'Delhi Summer ({T_summer-273.15:.0f}°C)', color='red', linewidth=2)
plt.semilogx(sizes_microns, eff_winter, label=f'Delhi Winter ({T_winter-273.15:.0f}°C)', color='blue', linewidth=2)

# Annotation: The "Brahmastra" Zone
plt.axvline(x=2.5, color='gray', linestyle='--', alpha=0.5)
plt.text(0.5, 50, 'PM 2.5\n(Low Efficiency)', color='gray', ha='center')

plt.axvline(x=10, color='green', linestyle='--', alpha=0.5)
plt.text(12, 50, 'Agglomerated\nClump (>10μm)\n(High Efficiency)', color='green', ha='center')

# Arrow showing the effect of your device
plt.annotate('Effect of Acoustic Agglomeration', 
             xy=(10, 85), xytext=(2.5, 85),
             arrowprops=dict(facecolor='black', shrink=0.05))

plt.title('Theoretical Capture Efficiency vs. Particle Size\n(Simulation of Stokes Number Mismatch)', fontsize=14)
plt.xlabel('Particle Diameter (microns)', fontsize=12)
plt.ylabel('Capture Efficiency (%)', fontsize=12)
plt.grid(True, which="both", ls="-", alpha=0.4)
plt.legend()
plt.tight_layout()

# Save the graph
plt.savefig('Stokes_Efficiency_Simulation.png', dpi=300)
plt.show()

print("Simulation Complete. Graph Generated.")