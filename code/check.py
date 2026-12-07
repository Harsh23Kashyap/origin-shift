"""Independent physical-unit loss checks and rational origin sign certificates."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import product,combinations
import json,hashlib,copy,time
ROOT=Path(__file__).resolve().parents[1]
def sgn(x):return (x>0)-(x<0)
def fstr(x):return str(x.numerator)+'/'+str(x.denominator)
def calc(y,errors,offset,scale):
    actual=[(v+offset)*scale for v in y];forecast=[(v+e+offset)*scale for v,e in zip(y,errors)];residual=[abs(e)*scale for e in errors];tp=fp=fn=tn=0
    for t,p in zip(actual,forecast):
        truth=t<scale*offset;pred=p<scale*offset
        if truth and pred:tp+=1
        elif pred:fp+=1
        elif truth:fn+=1
        else:tn+=1
    den=2*tp+fp+fn
    return {'truth':[fstr(v) for v in actual],'prediction':[fstr(v) for v in forecast],'MAE':fstr(sum(residual)/2),'MSE':fstr(sum(e**2 for e in residual)/2),'MAPE':fstr(sum(e/abs(t) for e,t in zip(residual,actual))*50) if all(actual) else None,'confusion':dict(TP=tp,FP=fp,FN=fn,TN=tn),'F1':fstr(Q(2*tp,den)) if den else None}
def diff(y,a,b,o):
    if any(v+o==0 for v in y):return None
    return sum((abs(x)-abs(z))/abs(v+o) for v,x,z in zip(y,a,b))*50

def verify(d):
    inp=json.loads((ROOT/'study/inputs.json').read_text());seal=json.loads((ROOT/'study/seal.json').read_text());assert d['input_sha256']==seal['input_sha256'] and d['protocol_sha256']==seal['protocol_sha256']
    assert hashlib.sha256((ROOT/'study/PROTOCOL.md').read_bytes()).hexdigest()==seal['protocol_sha256'];assert hashlib.sha256((ROOT/'study/inputs.json').read_bytes()).hexdigest()==seal['input_sha256']
    assert d['units']==inp['units'] and d['origin_domain']==inp['origin_domain'];profiles=list(product(inp['error_magnitudes'],repeat=2));domain=list(map(Q,inp['origin_domain']));bounds_checks=0;unit_checks=0;probes=0
    expected=list(product(combinations(inp['temperatures_C'],2),combinations(profiles,2)));assert len(d['cases'])==len(expected)==540
    for i,(c,(ys,(a,b))) in enumerate(zip(d['cases'],expected),1):
        assert c['id']==i and c['truth_C']==list(ys) and c['profile_A']==list(a) and c['profile_B']==list(b),'case identity'
        y=list(map(Q,ys));ea=[Q(a[0]),Q(-a[1])];eb=[Q(b[0]),Q(-b[1])];assert c['prediction_A_C']==[fstr(t+e) for t,e in zip(y,ea)] and c['prediction_B_C']==[fstr(t+e) for t,e in zip(y,eb)]
        for row,u in zip(c['unit_results'],inp['units']):
            o,k=Q(u['offset']),Q(u['scale']);A=calc(y,ea,o,k);B=calc(y,eb,o,k);assert row['A']==A and row['B']==B and row['unit']==u['name'],'unit loss';v=diff(y,ea,eb,o);assert row['difference_MAPE']==(fstr(v) if v is not None else None) and row['sign']==(sgn(v) if v is not None else None);unit_checks+=1
        cert=c['certificate'];poles=sorted({-v for v in y if domain[0]<=-v<=domain[1]});breaks=sorted(set(domain+poles));assert list(map(Q,cert['poles']))==poles;assert len(cert['regions'])==len(breaks)-1
        # Clear the signed denominators, rather than enumerating absolute-denominator lines.
        delta=[abs(x)-abs(z) for x,z in zip(ea,eb)];cuts=set(breaks)
        for r,(lo,hi) in zip(cert['regions'],zip(breaks,breaks[1:])):
            probe=(2*lo+hi)/3;signs=[sgn(t+probe) for t in y];coef=delta[0]*signs[0]+delta[1]*signs[1];constant=delta[0]*signs[0]*y[1]+delta[1]*signs[1]*y[0];root=-constant/coef if coef else None
            interior=root is not None and lo<root<hi
            assert [Q(r['lo']),Q(r['hi'])]==[lo,hi] and r['root']==(fstr(root) if interior else None),'root set'
            assert r['identical_tie']==(coef==constant==0)
            # The runner's positive-denominator polynomial differs by the sign of product.
            multiplier=signs[0]*signs[1];assert Q(r['slope'])==coef*multiplier and Q(r['intercept'])==constant*multiplier
            if interior:assert diff(y,ea,eb,root)==0;cuts.add(root)
            bounds_checks+=1
        cuts=sorted(cuts);assert len(cert['cells'])==len(cuts)-1
        for cell,(lo,hi) in zip(cert['cells'],zip(cuts,cuts[1:])):
            assert [Q(cell['lo']),Q(cell['hi'])]==[lo,hi]
            for x in [(3*lo+hi)/4,(lo+hi)/2,(lo+3*hi)/4]:assert sgn(diff(y,ea,eb,x))==cell['sign'];probes+=1
        assert len(cert['points'])==len(cuts)
        for point,x in zip(cert['points'],cuts):
            value=diff(y,ea,eb,x);assert Q(point['offset'])==x and point['status']==('undefined' if value is None else 'defined') and point['sign']==(None if value is None else sgn(value))
        assert cert['both_strict_signs']==({-1,1}<=set(cell['sign'] for cell in cert['cells']))
    # Independently reaggregate all denominators, signs and controls.
    up={}
    for i,j in combinations(range(3),2):
        vals=[(c['unit_results'][i]['sign'],c['unit_results'][j]['sign']) for c in d['cases']];valid=[(a,b) for a,b in vals if a is not None and b is not None];up[f'{i}-{j}']={'valid':len(valid),'undefined':540-len(valid),'strict_reversals':sum(a*b==-1 for a,b in valid),'ties_either':sum(a*b==0 for a,b in valid),'same_strict_order':sum(a*b==1 for a,b in valid)}
    assert d['summary']=={'cases':540,'unit_pairs':up,'origin_both_strict_signs':sum(c['certificate']['both_strict_signs'] for c in d['cases']),'cases_with_interior_root':sum(any(r['root'] for r in c['certificate']['regions']) for c in d['cases']),'cases_with_poles':sum(bool(c['certificate']['poles']) for c in d['cases'])},'summary'
    count={'normalized_absolute_metrics':0,'physical_event_decisions':0,'positive_scaling':0,'forecast_swap':0,'duplicate_profiles':0}
    for c in d['cases']:
        for row,u in zip(c['unit_results'],inp['units']):
            scale=Q(u['scale']);o=Q(u['offset']);y=list(map(Q,c['truth_C']));aa=list(map(Q,[c['profile_A'][0],-c['profile_A'][1]]));bb=list(map(Q,[c['profile_B'][0],-c['profile_B'][1]]))
            for name,e in [('A',aa),('B',bb)]:
                v=calc(y,e,Q(0),Q(1));assert Q(row[name]['MAE'])/scale==Q(v['MAE']) and Q(row[name]['MSE'])/scale**2==Q(v['MSE']);count['normalized_absolute_metrics']+=1;assert row[name]['confusion']==v['confusion'] and row[name]['F1']==v['F1'];count['physical_event_decisions']+=1
            v=diff(y,aa,bb,o);scaled=diff([7*t for t in y],[7*t for t in aa],[7*t for t in bb],7*o);assert scaled==v;count['positive_scaling']+=1;assert diff(y,bb,aa,o)==(-v if v is not None else None);count['forecast_swap']+=1
    for ys in combinations(inp['temperatures_C'],2):
        for a in profiles:
            ea=[Q(a[0]),Q(-a[1])]
            for u in inp['units']:assert diff(list(map(Q,ys)),ea,ea,Q(u['offset'])) in [None,Q(0)]
            count['duplicate_profiles']+=1
    assert d['controls']==count
    vals=[100*(Q(1)-Q(1082,100)/Q(v,100)) for v in [3691,1670]];assert d['source_baseline']['relative_MSE_reductions_percent']==list(map(fstr,vals));assert d['source_baseline']['computed_rounded_percent']==[71,35] and d['source_baseline']['abstract_rounding_matches']==[True,False];assert d['source_baseline']['table2_full_beats_retrieval_MAE'] is False and d['source_baseline']['table2_full_beats_retrieval_MSE'] is True
    return {'unit_rows':unit_checks,'affine_regions':bounds_checks,'interior_sign_probes':probes,'controls':count}
if __name__=='__main__':
    started=time.monotonic();raw=(ROOT/'results/study.json').read_bytes();data=json.loads(raw);coverage=verify(data);mutants={}
    for name in ['unit-loss','missing-case','root-boundary','summary']:
        d=copy.deepcopy(data)
        if name=='unit-loss':d['cases'][0]['unit_results'][1]['A']['MAPE']='999/1'
        elif name=='missing-case':d['cases'].pop()
        elif name=='root-boundary':d['cases'][0]['certificate']['cells'][0]['hi']='999/1'
        else:d['summary']['unit_pairs']['1-2']['strict_reversals']+=1
        try:verify(d)
        except AssertionError:mutants[name]={'rejected':True}
        else:raise AssertionError('Surviving corruption '+name)
    out={'status':'passed','coverage':coverage,'corruptions':mutants,'raw_sha256':hashlib.sha256(raw).hexdigest(),'seconds':time.monotonic()-started};(ROOT/'analysis/validation.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
