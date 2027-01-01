import sys
# compare placer transform with KiCad's geometry
def rd(p):
    C={};k=None
    for l in open(p):
        a=l.split()
        if a[0]=="C": k=a[1];C[k]=[a,[]]
        else: C[k][1].append(a)
    return C
A=rd(sys.argv[1]);B=rd(sys.argv[2]);bad=0
for l in open(sys.argv[3]):
    r,x,y,rot,s=l.split();x=float(x);y=float(y);rot=int(rot)//90
    for p,q in zip(A[r][1],B[r][1]):
        a=list(map(float,p[5:9]))
        if s=="1":a[0],a[2]=-a[2],-a[0]
        for _ in range(rot):a=[-a[3],a[0],-a[1],a[2]]
        a=[a[0]+x,a[1]+y,a[2]+x,a[3]+y];b=list(map(float,q[5:9]))
        if max(abs(i-j) for i,j in zip(a,b))>.03: bad+=1;print(r,p[1],a,b) if bad<6 else 0
print("mismatch",bad)
