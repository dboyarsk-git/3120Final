"""Optional ECGR3120 extension: coil inductance, official copper area, assumed winding pack.

Only conductor area, radius, separation, turns, current and copper conductivity are
baseline starter-kit constants. The winding fill factor, pack aspect ratio and
turn-center layout are scenario assumptions; results are engineering estimates.
"""
import csv
from pathlib import Path
import numpy as np
from scipy.special import ellipk, ellipe
import matplotlib.pyplot as plt

MU0 = 4*np.pi*1e-7
COIL_RADIUS_M = 0.350
COIL_SPACING_M = 0.350
N_TURNS = 155
FULL_CURRENT_A = 200.0
WIRE_AREA_M2 = 1.62e-4
COPPER_CONDUCTIVITY_S_M = 5.8e7
RAMP_S = 0.100

def loop_mutual(a, b, dz):
    """Neumann mutual inductance of coaxial filament circles, via elliptic integrals."""
    k2 = 4*a*b / ((a+b)**2 + dz**2)
    k = np.sqrt(k2)
    return MU0*np.sqrt(a*b)*((2/k-k)*ellipk(k2) - (2/k)*ellipe(k2))

def compute(fill_factor=0.65, radial_to_axial=1.0):
    """Assume a rectangular pack and distribute turn centers evenly on a 13x12 grid."""
    pack_area = N_TURNS*WIRE_AREA_M2/fill_factor
    radial = np.sqrt(pack_area*radial_to_axial)
    axial = pack_area/radial
    # Wheeler multilayer solenoid formula: radius, axial and radial pack lengths in inches.
    a = COIL_RADIUS_M/0.0254
    b = axial/0.0254
    c = radial/0.0254
    L_self = 1e-6*(.8*a*a*N_TURNS*N_TURNS)/(6*a+9*b+10*c)
    nr, nz = 13, 12
    r = COIL_RADIUS_M + ((np.arange(nr)+.5)/nr-.5)*radial
    z = ((np.arange(nz)+.5)/nz-.5)*axial
    RR, ZZ = np.meshgrid(r,z,indexing='ij')
    turn_r, turn_z = RR.ravel()[:N_TURNS], ZZ.ravel()[:N_TURNS]
    r1, r2 = turn_r[:,None], turn_r[None,:]
    dz = COIL_SPACING_M + turn_z[None,:] - turn_z[:,None]
    mutual = float(loop_mutual(r1,r2,dz).sum())
    Lpair = 2*(L_self+mutual)
    wire_length = N_TURNS*2*np.pi*COIL_RADIUS_M
    Rcoil = wire_length/(COPPER_CONDUCTIVITY_S_M*WIRE_AREA_M2)
    Rpair = 2*Rcoil
    didt = FULL_CURRENT_A/RAMP_S
    Vl = Lpair*didt
    Vr = Rpair*FULL_CURRENT_A
    Vpeak = Vl+Vr
    energy = .5*Lpair*FULL_CURRENT_A**2
    return dict(fill=fill_factor, aspect=radial_to_axial, pack_radial_m=radial,
                pack_axial_m=axial, self_H=L_self, mutual_H=mutual,
                pair_H=Lpair, wire_length_m=wire_length, coil_ohm=Rcoil,
                pair_ohm=Rpair, induced_V=Vl, resistive_V=Vr,
                peak_V=Vpeak, energy_J=energy, coupling=mutual/L_self)

def run(out_dir):
    out_dir=Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    res=compute()
    t=np.linspace(0,RAMP_S,251)
    I=FULL_CURRENT_A*t/RAMP_S
    B=0.079642927*I/FULL_CURRENT_A
    V_L=np.full_like(t,res['induced_V'])
    V_R=res['pair_ohm']*I
    V=V_L+V_R
    E=.5*res['pair_H']*I**2
    assert abs(res['pair_H']-2*(res['self_H']+res['mutual_H']))<1e-12
    assert np.allclose(V,V_L+V_R)
    assert np.isclose(E[-1],res['energy_J'])
    assert res['self_H']>res['mutual_H']>0
    assert np.isclose(res['pair_ohm']*FULL_CURRENT_A,res['resistive_V'])
    assert np.isclose(res['pair_ohm']*FULL_CURRENT_A**2,2*1451.0975,rtol=.01)
    fig,axes=plt.subplots(2,2,figsize=(10,6.6),constrained_layout=True)
    (a,b,c,d)=axes.flat
    a.plot(t*1e3,I); a.set(ylabel='Current per coil (A)',xlabel='Time (ms)',title='Controlled 0–200 A ramp')
    b.plot(t*1e3,B*1000); b.set(ylabel='Central field (mT)',xlabel='Time (ms)',title='Field tracks current')
    c.plot(t*1e3,V); c.set(ylabel='Required supply voltage (V)',xlabel='Time (ms)',title=f'Peak {res["peak_V"]:.1f} V at 100 ms')
    d.plot(t*1e3,E); d.set(ylabel='Stored energy (J)',xlabel='Time (ms)',title=f'Final {res["energy_J"]:.0f} J')
    for ax in axes.flat: ax.grid(alpha=.25)
    fig.savefig(out_dir/'bonus_inductance_transient_v2.png',dpi=180,bbox_inches='tight'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(9.2,4.8))
    ax.plot(t*1e3,V_L,label=f'Inductive L·dI/dt: {res["induced_V"]:.1f} V')
    ax.plot(t*1e3,V_R,label=f'Resistive R·I: {res["resistive_V"]:.1f} V peak')
    ax.plot(t*1e3,V,'k--',label=f'Total: {res["peak_V"]:.1f} V peak')
    ax.set(xlabel='Time (ms)',ylabel='Voltage (V)',title='100 ms current ramp · starter-kit 162 mm² conductor')
    ax.grid(alpha=.25); ax.legend()
    fig.savefig(out_dir/'bonus_inductance_breakdown_v2.png',dpi=180,bbox_inches='tight'); plt.close(fig)
    with open(out_dir/'bonus_inductance_sensitivity_v2.csv','w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['fill_factor','radial_axial_ratio','radial_pack_mm','axial_pack_mm','self_mH','mutual_mH','pair_mH','pair_resistance_ohm','induced_V','resistive_end_V','peak_V','stored_J'])
        for fill in (.55,.65,.75):
            for aspect in (.7,1.0,1.3):
                r=compute(fill,aspect)
                writer.writerow([fill,aspect,round(r['pack_radial_m']*1000,3),round(r['pack_axial_m']*1000,3),round(r['self_H']*1000,6),round(r['mutual_H']*1000,6),round(r['pair_H']*1000,6),round(r['pair_ohm'],8),round(r['induced_V'],4),round(r['resistive_V'],4),round(r['peak_V'],4),round(r['energy_J'],4)])
    return res
if __name__=='__main__':
    results=run(Path(__file__).resolve().parents[1]/'figures')
    for key,value in results.items(): print(key,round(value,8))
