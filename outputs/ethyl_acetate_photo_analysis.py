"""Typed dark/photo path overlay with actual reference spectra and QYs.
No DFT. No photochemical rates without light flux. Missing evidence stays null.
"""
import json,re,hashlib,zipfile
from pathlib import Path
from collections import Counter
import numpy as np
from rdkit import Chem
from ester_rules import EsterRules,mapped_species
from photo_rules import PhotoRules
from ethyl_acetate_co2 import unmap,co2_origins,ProvenanceThermo
from aromatic_rules import canonical_species
from reaction_rules_v3 import molecule

BASE=Path(__file__).resolve().parent
DATA=BASE.parent/'work/photochemistry'
MCM='https://mcm.york.ac.uk/MCM/rates/photolysis'
EA='https://uv-vis-spectral-atlas-mainz.org/uvvis/cross_sections/Organics%20%28carbonyls%29/Esters/CH3C%28O%29OC2H5_Smialek%282016%29_298K_114.5-320.0nm.txt'

def table(name):
    rows=[]
    for line in (DATA/name).read_text(errors='replace').splitlines():
        parts=line.split()
        try:row=[float(p) for p in parts]
        except ValueError:continue
        if len(row)>=2 and 100<=row[0]<=1000:rows.append(row)
    return np.array(rows)
def interpolate(d,x,col=1,scale=1):
    if not d[0,0]<=x<=d[-1,0]:return None
    return float(np.interp(x,d[:,0],d[:,col]))*scale

class Evidence:
    def __init__(self):
        self.sigma={'EA':table('ethyl_acetate_sigma.txt'),
                    'HCHO':table('hcho_meller00_cs.txt'),'CH3CHO':table('ch3cho_iupac03_cs_298.txt'),
                    'H2O2':table('h2o2_iupac2003_cs_298.txt')}
        self.qy={'HCHO_molecular':table('hcho_iupac03_h2_co_qy_298.txt'),
                 'HCHO_radical':table('hcho_iupac03_h_hco_qy_298.txt'),
                 'CH3CHO_radical':table('ch3cho_iupac03_qy_298.txt')}
    def channel(self,absorber,family):
        s=unmap(absorber)
        out={'absorber':absorber,'absorber_unmapped':s,'family':family,
             'minimum_successful_absorptions':1,'phase':'gas','data_temperature_K':298,
             'reference_nm':None,'reference_kind':None,'sigma_available':False,
             'channel_quantum_yield':None,'status':'待定','source':None,
             'note':'No molecule/channel-specific wavelength or quantum yield is assigned from bond energies.'}
        if s==canonical_species('CCOC(C)=O'):
            out.update(reference_nm=[190,230],reference_kind='absorption-based exploration window, NOT verified reaction window',
                       sigma_available=True,status='吸收有数据；具体光反应通道及量子产率待定',source=EA,
                       data_coverage_nm=[114.5,320],examples=[{'lambda_nm':w,'sigma_cm2':interpolate(self.sigma['EA'],w)} for w in (193,200,222)])
        elif s==canonical_species('C=O'):
            which='HCHO_molecular' if family=='formaldehyde molecular photolysis' else 'HCHO_radical'
            interval=[300,360] if which.endswith('molecular') else [300,338.75]
            out.update(reference_nm=interval,reference_kind='positive tabulated channel yield and absorption overlap; not a universal threshold',
                       sigma_available=True,status='有吸收谱与通道量子产率参考',source=MCM,
                       pressure='1 atm for adopted yield table; molecular channel pressure/T dependent above 330 nm',
                       channel_quantum_yield={'dataset':which,'unit':'reaction events per absorbed photon'},
                       examples=[{'lambda_nm':w,'sigma_cm2':interpolate(self.sigma['HCHO'],w,scale=1e-21),
                                  'phi_event':interpolate(self.qy[which],w)} for w in (300,320,350) if interval[0]<=w<=interval[1]])
        elif s==canonical_species('CC=O') and family=='carbonyl Norrish-I C-C alpha cleavage':
            out.update(reference_nm=[290,325],reference_kind='positive tabulated CH3+HCO channel yield',
                       sigma_available=True,status='有吸收谱与通道量子产率参考',source=MCM,
                       pressure='pressure not specified in downloaded CH3CHO QY text; do not extrapolate pressure',
                       channel_quantum_yield={'dataset':'CH3CHO_radical','unit':'reaction events per absorbed photon'},
                       examples=[{'lambda_nm':w,'sigma_cm2':interpolate(self.sigma['CH3CHO'],w),
                                  'phi_event':interpolate(self.qy['CH3CHO_radical'],w,col=2)} for w in (300,320)])
        elif s==canonical_species('OO') and family=='peroxide O-O photohomolysis':
            out.update(reference_nm=[235,350],reference_kind='sampled sigma data with adopted QY recommendation above 230 nm',
                       sigma_available=True,status='有吸收谱与通道量子产率参考',source=MCM,
                       channel_quantum_yield={'value':1.,'unit':'H2O2 dissociation events per absorbed photon',
                                             'note':'MCM/IUPAC recommendation >230 nm; OH product yield is twice event yield for this channel'},
                       examples=[{'lambda_nm':w,'sigma_cm2':interpolate(self.sigma['H2O2'],w),'phi_event':1.} for w in (254,308,320)])
        return out

class Assembly:
    def __init__(self,start,th,evidence,title):
        self.start=tuple(start);self.state=Counter(start);self.th=th;self.evidence=evidence;self.steps=[];self.title=title
        self.inventory=self.atoms(self.state);self.maps=self.atom_maps(self.state)
    @staticmethod
    def atoms(state):
        c=Counter()
        for s,n in state.items():
            for a in molecule(s).GetAtoms():c[a.GetSymbol()]+=n
        return c
    @staticmethod
    def atom_maps(state):
        c=Counter()
        for s,n in state.items():
            for a in molecule(s).GetAtoms():
                if a.GetAtomMapNum():c[a.GetAtomMapNum()]+=n
        return c
    def species(self,plain=None,carbon=None,radicals=None):
        hits=[]
        for s,n in self.state.items():
            if not n:continue
            if plain is not None and unmap(s)!=canonical_species(plain):continue
            m=molecule(s)
            if carbon is not None and not any(a.GetSymbol()=='C' and a.GetAtomMapNum()==carbon for a in m.GetAtoms()):continue
            if radicals is not None and sum(a.GetNumRadicalElectrons() for a in m.GetAtoms())!=radicals:continue
            hits.append(s)
        if len(hits)!=1:raise ValueError(('ambiguous selector',plain,carbon,radicals,hits))
        return hits[0]
    def apply(self,reactants,products,edge,photo=False):
        assert not co2_origins(tuple(self.state.elements())),'First CO2 already produced'
        before=tuple(sorted(self.state.elements()))
        self.state.subtract(reactants);assert min(self.state.values())>=0
        self.state.update(products)
        assert self.atoms(self.state)==self.inventory and self.atom_maps(self.state)==self.maps
        e={'reactants':tuple(reactants),'products':tuple(products),'before':before,
           'after':tuple(sorted(self.state.elements())),'family':edge['family'],'photons':1 if photo else 0,
           'edits':edge['edits']}
        if photo:
            assert len(reactants)==1
            e['optics']=self.evidence.channel(reactants[0],edge['family'])
            e['excited_state']=edge['excited_state']
            # The same atom change may also have a thermal channel. Do not
            # equate a labeled photo pathway with global necessity of light.
            r=EsterRules(reactants[0]);inf=r.info(r.initial)
            e['direct_ground_state_counterpart_exists']=any(tuple(sorted(n['key'].split('.')))==tuple(sorted(products)) for _,n,_ in r.generate(r.initial,inf))
        else:
            delta=Counter(products);delta.subtract(reactants)
            vals=[self.th.species(s)['H'] for s,n in delta.items() if n]
            e['dH_298']=sum(n*self.th.species(s)['H'] for s,n in delta.items() if n) if all(x is not None for x in vals) else None
        self.steps.append(e)
    def dark(self,reactants,predicate):
        reactants=tuple(sorted(reactants));r=EsterRules('.'.join(reactants));inf=r.info(r.initial)
        for t,new,edge in r.generate(r.initial,inf):
            products=tuple(sorted(new['key'].split('.')))
            affected={i for edit in edge['edits'] for i in edit['atoms']}
            if sum(bool(set(f)&affected) for f in inf['components'])!=len(reactants):continue
            if len(reactants)>1 and any(products.count(s)>=reactants.count(s) for s in set(reactants)):continue
            if predicate(products,edge):
                self.apply(reactants,products,edge);return
        raise ValueError(('dark channel not generated',reactants))
    def photo(self,absorber,family,predicate=lambda p:True):
        r=PhotoRules(absorber);inf=r.info(r.initial)
        assert not any(inf['r']) and unmap(absorber)!=canonical_species('O=O')
        for t,new,edge in r.light_channels(r.initial,inf):
            products=tuple(sorted(new['key'].split('.')))
            if edge['family']==family and predicate(products):
                self.apply((absorber,),products,edge,True);return
        raise ValueError(('photo channel not generated',absorber,family))
    def existing(self,e):
        target=tuple(sorted(e['products']))
        self.dark(e['reactants'],lambda p,f:p==target)
    def result(self):
        origins=co2_origins(tuple(self.state.elements()));assert origins
        photon_events=[s['optics'] for s in self.steps if s['photons']]
        widths=[p['reference_nm'] for p in photon_events]
        common=[max(w[0] for w in widths),min(w[1] for w in widths)] if widths and all(widths) else None
        if common and common[0]>common[1]:common=[]
        flow=self.state.copy();flow.subtract(self.start)
        return {'title':self.title,'steps':self.steps,'minimum_productive_absorptions_this_sequence':sum(s['photons'] for s in self.steps),
                'CO2_origins':origins,'net_flow':{s:n for s,n in flow.items() if n},
                'photo_events':photon_events,'common_selected_reference_window_nm':common,
                'status':'待定：至少一个光通道缺分子/通道量子产率' if any(p['channel_quantum_yield'] is None for p in photon_events) else '光步骤有参考；全路径动力学仍未验证'}

def main():
    th=ProvenanceThermo();ev=Evidence();raw=json.loads((BASE/'ethyl_acetate_co2.json').read_text())
    start=raw['start'];o2=mapped_species('O=O');paths=[]
    old=json.loads((BASE/'ethyl_acetate_paths.json').read_text(encoding='utf-8'))
    for p in old['selected_paths']:
        a=Assembly(start,th,ev,p['title'])
        try:
            for e in p['steps']:
                a.existing({'reactants':e['mapped_reactants'],'products':e['mapped_products']})
        except ValueError:
            continue  # A removed generic bond-swap rule cannot survive via a cached path.
        paths.append(a.result())
    # Reuse a generated dark prefix up to formaldehyde production.
    source=next(p for p in raw['paths'] if p['contains_CO_history'] and any(o['C_map']==1 for o in p['CO2_origins']) and len(p['steps'])==6)
    prefix=source['steps'][:3]
    def init(title):
        a=Assembly(start,th,ev,title)
        for e in prefix:a.existing(e)
        return a
    # P1: a pre-existing closed-shell intermediate absorbs one photon.
    a=init('P1 甲醛分子光解入口')
    a.photo(a.species('C=O',carbon=1),'formaldehyde molecular photolysis')
    a.dark((a.species('[C-]#[O+]',carbon=1),a.species('[OH]')),lambda p,e:any(unmap(s)==canonical_species('O[C]=O') for s in p))
    a.dark((a.species('O[C]=O',carbon=1),o2),lambda p,e:bool(co2_origins(p)))
    paths.append(a.result())
    # P2: H2O2 is generated in situ, not silently added as a new reagent.
    a=init('P2 原位H2O2光解入口')
    a.dark((a.species('C=O',carbon=1),o2),lambda p,e:any(unmap(s)==canonical_species('[CH]=O') for s in p) and any(unmap(s)==canonical_species('O[O]') for s in p))
    a.dark((a.species('[CH]=O',carbon=1),a.species('O[O]')),lambda p,e:any(unmap(s)==canonical_species('OO') for s in p) and any(unmap(s)==canonical_species('[C-]#[O+]') for s in p))
    a.photo(a.species('OO'),'peroxide O-O photohomolysis')
    a.dark((a.species('[C-]#[O+]',carbon=1),a.species('[OH]')),lambda p,e:any(unmap(s)==canonical_species('O[C]=O') for s in p))
    a.dark((a.species('O[C]=O',carbon=1),a.species('[OH]')),lambda p,e:bool(co2_origins(p)))
    paths.append(a.result())
    # P3: alpha-ethoxy H abstraction, cleavage, then acetaldehyde photolysis.
    a=Assembly(start,th,ev,'P3 乙醛Norrish-I光解入口')
    first=next(p['steps'][0] for p in raw['paths'] if p['root_stratum']==['open-shell pi H abstraction',[3]])
    a.existing(first)
    radical=next(s for s in first['products'] if any(x.GetAtomMapNum()==3 for x in molecule(s).GetAtoms()))
    a.dark((radical,),lambda p,e:any(unmap(s)==canonical_species('CC=O') for s in p) and any(unmap(s)==canonical_species('C[C]=O') for s in p))
    a.photo(a.species('CC=O',carbon=3),'carbonyl Norrish-I C-C alpha cleavage')
    a.dark((a.species('[CH]=O',carbon=3),o2),lambda p,e:any(unmap(s)==canonical_species('[C-]#[O+]') for s in p))
    a.dark((a.species('[C-]#[O+]',carbon=3),a.species('O[O]')),lambda p,e:bool(co2_origins(p)))
    paths.append(a.result())
    # P4: ester carbonyl photofission is a template candidate, NOT validated
    # from absorption data alone. Atom maps verify carbonyl carbon release.
    fuel=next(s for s in start if any(x.GetAtomMapNum()==2 for x in molecule(s).GetAtoms()))
    a=Assembly(start,th,ev,'P4 乙酸乙酯直接α光裂解（通道待定）')
    a.photo(fuel,'carbonyl Norrish-I C-C alpha cleavage')
    carboxy=next(s for s,n in a.state.items() if n and any(x.GetAtomMapNum()==2 for x in molecule(s).GetAtoms()))
    a.dark((carboxy,),lambda p,e:bool(co2_origins(p)))
    paths.append(a.result())
    # P5: two SERIAL one-photon events on different closed-shell molecules;
    # not simultaneous two-photon absorption or excitation of a radical.
    a=Assembly(start,th,ev,'P5 乙酸乙酯与甲醛串联吸光（入口通道待定）')
    a.photo(fuel,'carbonyl Norrish-I C-C alpha cleavage')
    carboxy=next(s for s,n in a.state.items() if n and any(x.GetAtomMapNum()==2 for x in molecule(s).GetAtoms()))
    a.dark((carboxy,),lambda p,e:any(unmap(s)==canonical_species('[C-]#[O+]') for s in p) and any(unmap(s)==canonical_species('CC[O]') for s in p))
    a.dark((a.species('CC[O]',carbon=3),o2),lambda p,e:any(unmap(s)==canonical_species('CC=O') for s in p) and any(unmap(s)==canonical_species('O[O]') for s in p))
    a.dark((a.species('[CH3]',carbon=1),a.species('O[O]')),lambda p,e:any(unmap(s)==canonical_species('C[O]') for s in p))
    a.dark((a.species('C[O]',carbon=1),o2),lambda p,e:any(unmap(s)==canonical_species('C=O') for s in p) and any(unmap(s)==canonical_species('O[O]') for s in p))
    a.photo(a.species('C=O',carbon=1),'formaldehyde molecular photolysis')
    a.dark((a.species('[C-]#[O+]',carbon=1),a.species('O[O]')),lambda p,e:bool(co2_origins(p)))
    paths.append(a.result())
    result={'scope':'gas phase, closed-shell ground-state absorbers only, one photon per productive event, no radical/O2 direct excitation',
            'no_DFT':True,'same_initial_atom_inventory':start,'paths':paths,
            'count_definition':'Minimum productive absorption events on the specified typed sequence, not average photons per CO2',
            'global_CO2_minimum_photons_in_model':0,
            'global_minimum_note':'Dark CO2 paths already exist. A photo-labeled edge requires light; its net products need not be exclusive to light.',
            'excluded':['radical excitation','direct triplet O2 excitation','multiphoton absorption','sensitization','photoheating'],
            'spectral_data_notes':{'ethyl_acetate_negative_rows':int(np.sum(ev.sigma['EA'][:,1]<0)),
                                   'negative_cross_sections':'Preserved as experimental baseline/noise; not physical negative absorption and not evidence of exact zero.',
                                   'outside_measurement_range':'unknown, not zero'},
            'light_flux':None,'J_rates':None,'evidence_sources':{'MCM':MCM,'ethyl_acetate_sigma':EA,
                'Norrish_I':'https://goldbook.iupac.org/terms/view/N04219','Norrish_II':'https://goldbook.iupac.org/terms/view/N04218'}}
    (BASE/'ethyl_acetate_photo_paths.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    print('PASS',len(paths),'paths; photon counts',[p['minimum_productive_absorptions_this_sequence'] for p in paths])
    for p in paths[4:]:print(p['title'],p['status'],p['CO2_origins'])

if __name__=='__main__':main()
