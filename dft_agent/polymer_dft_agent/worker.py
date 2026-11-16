"""Trusted worker; the agent supplies data, never executable code."""
import argparse,json,os,time,traceback
from pathlib import Path
from .store import read,write,PROTOCOL

def execute(root):
 from . import surface as qm
 import numpy as np
 from pyscf import lib
 from pyscf.geomopt import geometric_solver,addons
 from pyscf.hessian import thermo
 root=Path(root);task=read(root/'task.json');model=task['model'];op=task['operation'];r=task['resources'];lib.num_threads(r['cpus']);os.environ['QM_MEMORY_MB']=str(r['memory_mb'])
 t=time.time();write(root/'worker_state.json',{'state':'RUNNING','started':t,'pid':os.getpid()})
 try:
  coords=np.asarray(task.get('coordinates') or [a[1:] for a in model['atoms']],dtype=float)
  basis=PROTOCOL['singlepoint_basis'] if op=='singlepoint' else PROTOCOL['optimization_basis'];mol=qm.molecule(model,basis,coords)
  surf=qm.Surface(model,root,uks=model.get('uks',False) or bool(model['spin']) or model.get('formal_radicals',0)>1,mode='ts' if op=='ts' else 'frequency' if op=='frequency' else 'minimum')
  density=root/'checked_density.chk'
  if (root/'progress.json').exists() and op in ('optimize','ts'):
   old=read(root/'progress.json');mol.set_geom_(np.asarray(old['coordinates_angstrom']),unit='Angstrom')
   if density.exists():surf.dm=lib.chkfile.load(str(density),'dm')
  if op in ('optimize','ts'):
   kwargs={'maxsteps':80} if op=='optimize' else {'maxsteps':45,'transition':True,'hessian':'first'}
   if model.get('constraints'):
    (root/'constraints.txt').write_text(model['constraints']);kwargs['constraints']=str(root/'constraints.txt')
   converged,mol=geometric_solver.kernel(addons.as_pyscf_method(mol,surf),**kwargs)
   if not converged:raise RuntimeError('Geometry did not converge')
   surf.force_check=True;energy,grad=surf(mol);check=surf.previous;topology=qm.check_connectivity(model,mol.atom_coords(unit='Angstrom'))
   result={'energy_hartree':float(energy),'coordinates':mol.atom_coords(unit='Angstrom').tolist(),'geometry_converged':True,'connectivity':topology,'geometry_accepted':topology['distance_topology_matches'] if op=='optimize' else False,'s2':check['s2'],'ts_status':'candidate_requires_frequency_and_connections' if op=='ts' else None}
  elif op in ('frequency','singlepoint'):
   mf,check=surf.solve(mol);result={'energy_hartree':float(mf.e_tot),'coordinates':coords.tolist(),'stability':check,'s2':float(mf.spin_square()[0]) if surf.uks else 0.0}
   if op=='frequency':
    h=mf.Hessian().kernel();masses=mol.atom_mass_list().copy()
    for i,iso in enumerate(model.get('isotopes',[])):
     if iso:
      from rdkit import Chem
      masses[i]=Chem.GetPeriodicTable().GetMassForIsotope(Chem.GetPeriodicTable().GetAtomicNumber(model['atoms'][i][0]),iso)
      if masses[i]<=0:raise ValueError('Isotope mass unavailable')
    analysis=thermo.harmonic_analysis(mol,h,mass=masses,imaginary_freq=True);f=np.asarray(analysis['freq_wavenumber']);freq=np.asarray(analysis['freq_au']);zpe=float(thermo.thermo(mf,analysis['freq_au'],298.15,101325)['ZPE'][0]);imag=[i for i,x in enumerate(f) if abs(x.imag)>20];small=[float(abs(x.imag)) for x in f if 1e-6<abs(x.imag)<=20]
    result.update(frequencies_real_cm1=f.real.tolist(),frequencies_imag_cm1=f.imag.tolist(),imaginary_mode_indices=imag,normal_modes=np.asarray(analysis['norm_mode']).real.tolist(),zpe_hartree=zpe,zpe_scaled_hartree=zpe*PROTOCOL['zpe_scale'],small_imaginary_cm1=small,frequency_review_pending=bool(small),minimum_supported=not imag and not small,ts_frequency_candidate=len(imag)==1 and not small,hessian_asymmetry_max=float(np.max(np.abs(h-h.transpose(1,0,3,2)))),mass_convention='Explicit isotopes use RDKit isotope masses; others PySCF standard masses',barrier_verified=False)
  else:raise ValueError('Unsupported operation')
  result.update(operation=op,protocol=PROTOCOL,seconds=time.time()-t,model_digest=task['model_digest'],chemical_assessment='pending')
  write(root/'result.json',result);write(root/'worker_state.json',{'state':'COMPLETED','seconds':time.time()-t})
 except Exception as e:
  write(root/'failure.json',{'error':str(e),'traceback':traceback.format_exc(),'seconds':time.time()-t});write(root/'worker_state.json',{'state':'FAILED'});raise
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('directory');ap.add_argument('--supervise',action='store_true');args=ap.parse_args()
 if args.supervise:
  import subprocess,sys
  root=Path(args.directory);limit=read(root/'task.json')['resources']['time_limit_seconds'];child=subprocess.Popen([sys.executable,'-m','polymer_dft_agent.worker',str(root)],creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
  try:child.wait(timeout=limit)
  except subprocess.TimeoutExpired:
   if os.name=='nt':subprocess.run(['taskkill','/PID',str(child.pid),'/T','/F'],capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
   else:child.kill();child.wait()
   write(root/'worker_state.json',{'state':'TIMEOUT','seconds':limit})
 else:execute(args.directory)
