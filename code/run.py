"""Exact unit-origin evaluation of a prospectively fixed forecast cohort."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations,product
import json,hashlib,time
ROOT=Path(__file__).resolve().parents[1]
def enc(x):return f'{x.numerator}/{x.denominator}'
def sign(x):return (x>0)-(x<0)
def evaluate(y,p,offset,scale=F(1)):
    truth=[scale*(v+offset) for v in y];pred=[scale*(v+offset) for v in p];e=[abs(a-b) for a,b in zip(truth,pred)]
    counts={'TP':sum(a<scale*offset and b<scale*offset for a,b in zip(truth,pred)),'FP':sum(a>=scale*offset and b<scale*offset for a,b in zip(truth,pred)),'FN':sum(a<scale*offset and b>=scale*offset for a,b in zip(truth,pred)),'TN':sum(a>=scale*offset and b>=scale*offset for a,b in zip(truth,pred))}
    den=2*counts['TP']+counts['FP']+counts['FN']
    return {'truth':list(map(enc,truth)),'prediction':list(map(enc,pred)),'MAE':enc(sum(e)/2),'MSE':enc(sum(v*v for v in e)/2),'MAPE':None if 0 in truth else enc(50*sum(a/abs(b) for a,b in zip(e,truth))),'confusion':counts,'F1':enc(F(2*counts['TP'],den)) if den else None}
def difference(y,pa,pb,o):
    a=evaluate(y,pa,o)['MAPE'];b=evaluate(y,pb,o)['MAPE'];return None if a is None else F(a)-F(b)
def certificate(y,pa,pb,end):
    poles=sorted(set(-v for v in y if 0<=-v<=end));bounds=sorted(set([F(0),end]+poles));d=[abs(a-v)-abs(b-v) for a,b,v in zip(pa,pb,y)];regions=[];allcuts=set(bounds)
    for lo,hi in zip(bounds,bounds[1:]):
        mid=(lo+hi)/2;s1,s2=[sign(v+mid) for v in y];slope=d[0]*s2+d[1]*s1;intercept=d[0]*s2*y[1]+d[1]*s1*y[0];root=-intercept/slope if slope else None
        if root is not None and lo<root<hi:allcuts.add(root)
        regions.append({'lo':enc(lo),'hi':enc(hi),'slope':enc(slope),'intercept':enc(intercept),'root':enc(root) if root is not None and lo<root<hi else None,'identical_tie':slope==intercept==0})
    cuts=sorted(allcuts);cells=[]
    for a,b in zip(cuts,cuts[1:]):cells.append({'lo':enc(a),'hi':enc(b),'sign':sign(difference(y,pa,pb,(a+b)/2))})
    points=[{'offset':enc(o),'status':'undefined' if o in poles else 'defined','sign':None if o in poles else sign(difference(y,pa,pb,o))} for o in cuts]
    return {'poles':list(map(enc,poles)),'regions':regions,'cells':cells,'points':points,'both_strict_signs':{-1,1}.issubset({x['sign'] for x in cells})}
def summary(cases):
    unitpairs={}
    for i,j in combinations(range(3),2):
        pairs=[(c['unit_results'][i]['difference_MAPE'],c['unit_results'][j]['difference_MAPE']) for c in cases];v=[(F(a),F(b)) for a,b in pairs if a is not None and b is not None]
        unitpairs[f'{i}-{j}']={'valid':len(v),'undefined':len(pairs)-len(v),'strict_reversals':sum(a*b<0 for a,b in v),'ties_either':sum(a==0 or b==0 for a,b in v),'same_strict_order':sum(a*b>0 for a,b in v)}
    return {'cases':len(cases),'unit_pairs':unitpairs,'origin_both_strict_signs':sum(c['certificate']['both_strict_signs'] for c in cases),'cases_with_interior_root':sum(any(r['root'] is not None for r in c['certificate']['regions']) for c in cases),'cases_with_poles':sum(bool(c['certificate']['poles']) for c in cases)}
def main():
    t=time.monotonic();inp=json.loads((ROOT/'study/inputs.json').read_text());seal=json.loads((ROOT/'study/seal.json').read_text())
    for filename,key in [('inputs.json','input_sha256'),('PROTOCOL.md','protocol_sha256')]:assert hashlib.sha256((ROOT/'study'/filename).read_bytes()).hexdigest()==seal[key]
    profiles=list(product(inp['error_magnitudes'],repeat=2));cases=[];controls={'normalized_absolute_metrics':0,'physical_event_decisions':0,'positive_scaling':0,'forecast_swap':0,'duplicate_profiles':0};end=F(inp['origin_domain'][1])
    for temperatures in combinations(inp['temperatures_C'],2):
        y=list(map(F,temperatures))
        for ia,ib in combinations(range(9),2):
            a,b=profiles[ia],profiles[ib];pa=[y[0]+a[0],y[1]-a[1]];pb=[y[0]+b[0],y[1]-b[1]];unitrows=[];base=[evaluate(y,p,F(0)) for p in [pa,pb]]
            for unit in inp['units']:
                o,sc=F(unit['offset']),F(unit['scale']);vals=[evaluate(y,p,o,sc) for p in [pa,pb]]
                for v,ref in zip(vals,base):
                    assert F(v['MAE'])/sc==F(ref['MAE']) and F(v['MSE'])/sc**2==F(ref['MSE']);controls['normalized_absolute_metrics']+=1
                    assert v['confusion']==ref['confusion'] and v['F1']==ref['F1'];controls['physical_event_decisions']+=1
                diff=None if vals[0]['MAPE'] is None else F(vals[0]['MAPE'])-F(vals[1]['MAPE'])
                scaled=[evaluate([7*v for v in y],[7*v for v in p],7*o,sc) for p in [pa,pb]]
                assert [v['MAPE'] for v in scaled]==[v['MAPE'] for v in vals];controls['positive_scaling']+=1
                swap=difference(y,pb,pa,o);assert swap is None if diff is None else swap==-diff;controls['forecast_swap']+=1
                unitrows.append({'unit':unit['name'],'A':vals[0],'B':vals[1],'difference_MAPE':enc(diff) if diff is not None else None,'sign':sign(diff) if diff is not None else None})
            cases.append({'id':len(cases)+1,'truth_C':temperatures,'profile_A':a,'profile_B':b,'prediction_A_C':list(map(enc,pa)),'prediction_B_C':list(map(enc,pb)),'unit_results':unitrows,'certificate':certificate(y,pa,pb,end)})
        for a in profiles:
            pa=[y[0]+a[0],y[1]-a[1]]
            for unit in inp['units']:
                v=difference(y,pa,pa,F(unit['offset']));assert v in [None,F(0)]
            controls['duplicate_profiles']+=1
    source=inp['source_aggregates'];m=source['table4_MSE'];improvements=[100*(1-F(m['Informer+Ret'])/F(m[x])) for x in ['HRRR','Chronos']]
    t2=source['table2'];assert F(t2['Informer+Dec+Ret']['MSE'])<F(t2['Informer+Ret']['MSE']) and F(t2['Informer+Dec+Ret']['MAE'])>F(t2['Informer+Ret']['MAE'])
    out={'schema':'origin-shift-results-v1','input_sha256':seal['input_sha256'],'protocol_sha256':seal['protocol_sha256'],'units':inp['units'],'origin_domain':inp['origin_domain'],'source_baseline':{'relative_MSE_reductions_percent':list(map(enc,improvements)),'computed_rounded_percent':list(map(round,improvements)),'abstract_printed_percent':source['abstract_rounded_improvement_percent'],'abstract_rounding_matches':[round(v)==r for v,r in zip(improvements,source['abstract_rounded_improvement_percent'])],'table2_full_beats_retrieval_MSE':True,'table2_full_beats_retrieval_MAE':False},'controls':controls,'cases':cases,'summary':summary(cases)}
    raw=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode();(ROOT/'results/study.json').write_bytes(raw);print(json.dumps({'seconds':time.monotonic()-t,'raw_sha256':hashlib.sha256(raw).hexdigest(),'summary':out['summary'],'controls':controls}))
if __name__=='__main__':main()
