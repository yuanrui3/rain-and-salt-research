"""Score the same selected nights and surface assignment under both shaders."""
from coupled_audit_quota import HERE,sha256,stored,F

PLAN='fffee54b4c69371f2550810ae49eb6f7cf93c5e94869a489c83a34ad9df1f9bf'
MODES=('reference','neural')

def witness(mode):
    lines=(HERE/'coupled-audit-quota.txt').read_text().splitlines()
    t,=[i for i,line in enumerate(lines) if line.startswith(mode+' witness ')]
    labels=list(map(int,lines[t+1].split()[1]))
    picks=set(map(int,lines[t+4].split()[1:]))
    assert len(labels)==128 and all(labels.count(i)==32 for i in range(4))
    assert len(picks)==int(lines[t].split()[2]) and picks<=set(range(128))
    return labels,picks

def main():
    assert __debug__ and sha256((HERE/'CoupledAuditJointPlan.md').read_bytes()).hexdigest()==PLAN
    grid=stored(512)
    def gap(key,i,t):
        return F(float(grid[key][i,int(t),labels[i]]))
    def show(name):
        pair=[sum(gap(key,i,i in picks) for i in range(128))/128 for key in MODES]
        print(name,len(picks),*(f'{float(v):.12f}' for v in pair))
        return min(pair)>0
    print('assignment switches analytic neural')
    for mode in MODES:
        labels,picks=witness(mode)
        success=show(mode)
    if not success:
        def gain(i):
            return min(gap(k,i,1)-gap(k,i,0) for k in MODES)
        for j in sorted(set(range(128))-picks,key=lambda i:(-gain(i),i)):
            picks.add(j)
            if show('add-'+str(j)):
                break
if __name__=='__main__':
    main()
