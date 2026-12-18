# T142a 별 해법(A1 = 0 = 출발과 같은 프레임 → A1 안 잼): N1 adapt(G ±8 다시 맞춤) · G 띠 · N2 띠(탱크 멈춤) 최솟값. python t142a_s0.py <json> L x,y
import sys, json, numpy as np, sim36
l=json.load(open(sys.argv[1])); L=int(sys.argv[2]); l['star']=tuple(map(float,sys.argv[3].split(',')))
N1s=np.arange(10,38); Gs=np.arange(120,230); N2s=np.arange(0,32)
g=np.meshgrid(N1s,Gs,N2s,indexing='ij'); x2,x3,x4=(x.ravel() for x in g)
A=np.full(len(x2),L); B=A+x2; A2=B+x3; B2=A2+x4
q=sim36.run(l,A,B,A2=A2,B2=B2,L=L,maxf=L+1300)
S=((q['res']==1)&q['got']).reshape(len(N1s),len(Gs),len(N2s)); fu=q['fuel'].reshape(S.shape); W=(q['res']==1).reshape(S.shape)
def runlen(row):
    out=np.zeros(len(row),int); j=0
    while j<len(row):
        if row[j]:
            k=j
            while k<len(row) and row[k]: k+=1
            out[j:k]=k-j; j=k
        else: j+=1
    return out
best=[]
for i in range(len(N1s)):
    for j in range(8,len(Gs)-8):
        for k in range(len(N2s)):
            if not S[i,j,k]: continue
            # N2 띠: 탱크 빈 뒤 멈춤
            row=S[i,j].copy(); z=np.where(fu[i,j]<=1e-9)[0]
            if len(z): row[z[0]+1:]=False
            bN2=runlen(row)[k]; bG=runlen(S[i,:,k])[j]
            col=np.array([S[ii,j-8:j+9,k].any() for ii in range(len(N1s))])
            zz=np.where(fu[:,j,k]<=1e-9)[0]
            if len(zz): col[zz[0]+1:]=False
            bN1=runlen(col)[i]
            best.append((min(bN1,bG,bN2),bN1,bG,bN2,int(N1s[i]),int(Gs[j]),int(N2s[k])))
best.sort(reverse=True); print('ratio local',round(S.sum()/max(W.sum(),1),3)); [print(b) for b in best[:3]]
