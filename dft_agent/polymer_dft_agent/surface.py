"""Small PySCF runner: checked wavefunctions precede every returned gradient."""
import argparse,contextlib,json,os,time,traceback,hashlib
from pathlib import Path
import numpy as np
from pyscf import gto,dft,lib
from pyscf.scf import stability
from pyscf.geomopt import geometric_solver,addons
from pyscf.hessian import thermo

ROOT=Path(__file__).resolve().parent

def dump(path,data):
    temp=path.with_suffix(path.suffix+'.tmp');temp.write_text(json.dumps(data,indent=2,default=lambda x:x.tolist() if hasattr(x,'tolist') else str(x)));temp.replace(path)
def molecule(model,basis,coords=None):
    return gto.M(atom=[(a[0],a[1:]) for a in model['atoms']] if coords is None else [(a[0],r) for a,r in zip(model['atoms'],coords)],
                 basis=basis,unit='Angstrom',spin=model['spin'],charge=model['charge'],symmetry=False,verbose=4,max_memory=int(os.environ.get('QM_MEMORY_MB','8000')))
def meanfield(mol,uks=False):
    mf=(dft.UKS(mol) if uks or mol.spin else dft.RKS(mol))
    mf.xc='PBE0';mf.disp='d3bj';mf.grids.level=4;mf.conv_tol=1e-9;mf.max_cycle=150
    return mf

@contextlib.contextmanager
def checked_davidson(records):
    original=stability.lib.davidson
    def checked(aop,x0,precond,**kwargs):
        conv,e,v=lib.linalg_helper.davidson1(lambda xs:[aop(x) for x in xs],x0,precond,**kwargs)
        records.append({'solver_converged':bool(np.all(conv)),'eigenvalues':np.asarray(e).tolist()})
        if not np.all(conv):raise RuntimeError('Stability eigensolver did not converge')
        return (e[0],v[0]) if kwargs.get('nroots',1)==1 else (e,v)
    stability.lib.davidson=checked
    try:yield
    finally:stability.lib.davidson=original

def check_stability(mf,reason='explicit'):
    records=[]
    if not mf.converged:raise RuntimeError('SCF did not converge')
    for repair in range(3):
        with checked_davidson(records):
            if isinstance(mf,dft.uks.UKS):
                mo,ok=stability.uhf_internal(mf,with_symmetry=False,return_status=True,nroots=1,tol=1e-4)
            else:
                mo,ok=stability.rhf_internal(mf,with_symmetry=False,return_status=True,nroots=1,tol=1e-4)
        if ok:return {'performed':True,'reason':reason,'internal_stable':True,'repair_count':repair,'checks':records}
        if repair==2:raise RuntimeError('Wavefunction remains unstable after two repairs')
        mf.kernel(dm0=mf.make_rdm1(mo,mf.mo_occ))
        if not mf.converged:raise RuntimeError('Stability repair SCF did not converge')

def stable_scf(mf,dm=None,perform_check=True,reason='explicit'):
    mf.kernel(dm0=dm)
    if not mf.converged:raise RuntimeError('SCF did not converge')
    if perform_check:return check_stability(mf,reason)
    return {'performed':False,'reason':'not_triggered','internal_stable':None,'repair_count':0,'checks':[]}

def stability_reasons(*,first=False,endpoint=False,high_risk=False,s2_change=0.,density_change=0.,scf_cycles=0,excitation_roots=None,response_failed=False):
    """Use already available physical excitation roots; never launch TDDFT as a precheck."""
    reasons=[]
    if first:reasons.append('initial_geometry')
    if endpoint:reasons.append('final_geometry')
    if high_risk:reasons.append('bond_pair_breaking_or_merging')
    if abs(s2_change)>.3:reasons.append('spin_change')
    if density_change>.5:reasons.append('density_change')
    if scf_cycles>30:reasons.append('slow_scf_convergence')
    if response_failed:reasons.append('excitation_response_failed')
    if excitation_roots is not None:
        roots=np.asarray(excitation_roots)
        if np.any(~np.isfinite(roots)) or np.any(np.abs(roots.imag)>1e-8) or np.any(roots.real<0):reasons.append('negative_complex_or_invalid_excitation')
    return reasons

class Surface:
    def __init__(self,model,out,uks=False,mode='minimum',seed_dm=None):
        self.model=model;self.out=out;self.uks=uks;self.mode=mode;self.dm=seed_dm
        self.previous=None;self.count=0;self.last_mf=None;self.force_check=False
        self.excitation_roots=None;self.response_failed=False
    def closed_seed(self,mf):
        dm=dft.RKS(mf.mol).get_init_guess();return np.array([dm*.5,dm*.5])
    def fragment_seed(self,mf):
        fragments=self.model.get('fragments')
        if not fragments:return self.closed_seed(mf)
        nao=mf.mol.nao_nr();dm=np.zeros((2,nao,nao));slices=mf.mol.aoslice_by_atom()
        for k,indices in enumerate(fragments):
            frag=self.model.copy();frag['atoms']=[self.model['atoms'][i] for i in indices];frag['spin']=1
            fm=molecule(frag,mf.mol.basis,coords=mf.mol.atom_coords(unit='Angstrom')[indices]);ff=meanfield(fm,True)
            ff.verbose=0;ff.kernel()
            if not ff.converged:raise RuntimeError('Fragment seed SCF failed')
            fdm=ff.make_rdm1();fdm=fdm if k%2==0 else fdm[::-1]
            aos=np.concatenate([np.arange(slices[i,2],slices[i,3]) for i in indices])
            for spin in range(2):dm[spin][np.ix_(aos,aos)]=fdm[spin]
        return dm
    def solve(self,mol):
        mf=meanfield(mol,self.uks);mf.chkfile=str(self.out/'wavefunction.chk')
        initial=self.uks and mol.spin==0 and self.dm is None
        alternatives=[]
        reasons=stability_reasons(first=self.count==0,endpoint=self.force_check,
              high_risk=self.mode in ('scan','ts') or bool(self.model.get('fragments')),
              excitation_roots=self.excitation_roots,response_failed=self.response_failed)
        if initial:
            for name,seed in [('closed',self.closed_seed),('broken_symmetry',self.fragment_seed)]:
                alt=meanfield(mol,True);alt.chkfile=str(self.out/(name+'.chk'))
                check=stable_scf(alt,seed(alt),reason='initial_seed_comparison');alternatives.append((alt,check,name))
            mf,check,label=min(alternatives,key=lambda x:x[0].e_tot)
        else:
            check=stable_scf(mf,self.dm,perform_check=bool(reasons),reason=','.join(reasons));label='continued_density' if self.dm is not None else 'default'
        spin=float(mf.spin_square()[0]) if isinstance(mf,dft.uks.UKS) else 0.0
        dm=mf.make_rdm1();spin_change=0.0;density_change=0.0;s2_change=0.0
        if self.previous is not None:
            density_change=float(np.linalg.norm(dm-self.dm));s2_change=abs(spin-self.previous['s2'])
        post_reasons=stability_reasons(s2_change=s2_change,density_change=density_change,scf_cycles=getattr(mf,'cycles',0))
        if post_reasons and not check['performed']:
            check=check_stability(mf,','.join(post_reasons));dm=mf.make_rdm1()
            spin=float(mf.spin_square()[0]) if isinstance(mf,dft.uks.UKS) else 0.0
        reasons+=post_reasons
        if self.previous is not None and dm.ndim==3:
            spin_change=float(np.linalg.norm((dm[0]-dm[1])-(self.dm[0]-self.dm[1])))
            if self.model.get('fragments') and (abs(spin-self.previous['s2'])>0.3 or spin_change>0.5):
                for name,seed in [('closed',self.closed_seed),('broken_symmetry',self.fragment_seed)]:
                    alt=meanfield(mol,True);alt.chkfile=str(self.out/(name+'.chk'))
                    altcheck=stable_scf(alt,seed(alt));alternatives.append((alt,altcheck,name))
                alternatives.append((mf,check,label));mf,check,label=min(alternatives,key=lambda x:x[0].e_tot)
                spin=float(mf.spin_square()[0]);dm=mf.make_rdm1()
        xyz=mol.atom_coords()
        discontinuity=False
        if self.previous is not None:
            rms=float(np.sqrt(np.mean((xyz-self.previous['xyz'])**2)))
            discontinuity=bool(rms<.02 and abs(mf.e_tot-self.previous['energy'])>.01 and bool(alternatives))
        record={'point':self.count,'time':time.time(),'energy_hartree':float(mf.e_tot),'s2':spin,'spin_density_change_norm':spin_change,
                'seed':label,'stability':check,'stability_trigger_reasons':reasons,'total_density_change_norm':density_change,'nao':mol.nao_nr(),'coordinates_angstrom':mol.atom_coords(unit='Angstrom').tolist(),
                'alternatives':[{'seed':n,'energy':float(a.e_tot),'s2':float(a.spin_square()[0])} for a,c,n in alternatives],
                'possible_discontinuity':discontinuity}
        with (self.out/'wavefunction_history.jsonl').open('a') as f:f.write(json.dumps(record,default=lambda x:x.tolist())+'\n')
        dump(self.out/'progress.json',record)
        if discontinuity and self.mode in ('ts','frequency'):raise RuntimeError('Electronic branch discontinuity; no smooth TS/frequency accepted')
        self.previous={'xyz':xyz.copy(),'energy':mf.e_tot,'s2':spin};self.dm=dm;self.last_mf=mf;self.count+=1
        lib.chkfile.dump(str(self.out/'checked_density.chk'),'dm',dm)
        return mf,check
    def __call__(self,mol):
        t=time.monotonic()
        mf,check=self.solve(mol)
        solved=time.monotonic()
        gradient=mf.nuc_grad_method().kernel()
        if not np.all(np.isfinite(gradient)):raise RuntimeError('Nonfinite nuclear gradient')
        with (self.out/'gradient_timing.jsonl').open('a') as f:f.write(json.dumps({'point':self.count-1,'scf_and_optional_stability_seconds':solved-t,'gradient_seconds':time.monotonic()-solved,'stability_performed':check['performed']})+'\n')
        return mf.e_tot,gradient

def check_connectivity(model,coords):
    from scipy.spatial.distance import cdist
    from rdkit import Chem
    pt=Chem.GetPeriodicTable();table={a[0]:pt.GetRcovalent(pt.GetAtomicNumber(a[0])) for a in model['atoms']};dist=cdist(coords,coords)
    bonds={tuple(sorted((model['maps'].index(a),model['maps'].index(b)))) for a,b,o in model['bonds']}
    missing=[];extra=[]
    for i,a in enumerate(model['atoms']):
        for j in range(i):
            bonded=dist[i,j]<1.3*(table[a[0]]+table[model['atoms'][j][0]])
            expected=(j,i) in bonds
            if expected and not bonded:missing.append([model['maps'][j],model['maps'][i],float(dist[i,j])])
            if bonded and not expected:extra.append([model['maps'][j],model['maps'][i],float(dist[i,j])])
    return {'distance_topology_matches':not missing and not extra,'missing':missing,'extra':extra,'note':'Distance topology check does not certify bond order or mechanism.'}
