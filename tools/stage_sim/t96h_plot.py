# T96h: 후보 배치 그림. python t96h_plot.py <후보 목록 파일: [(이름,dA,Js,Ds),...]> → _plot.png
import t96h as H, numpy as np, sim24 as S, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
C=eval(open(sys.argv[1]).read())
fig,axs=plt.subplots(len(C),1,figsize=(12,3.2*len(C)))
for ax,(name,dA,Js,Ds) in zip(np.atleast_1d(axs),C):
    lay,pairs=H.build2((836+dA[0],179+dA[1]),Js,Ds)
    o=S.run(lay,[0],[76],maxf=2400,trace=True)
    X=[t[0][0] for t in o['tr']]; Y=[t[1][0] for t in o['tr']]
    seg=[[]]
    for x,y in zip(X,Y):
        if seg[-1] and abs(x-seg[-1][-1][0])+abs(y-seg[-1][-1][1])>15: seg.append([])
        seg[-1].append((x,y))
    for s_ in seg: ax.plot([p[0] for p in s_],[p[1] for p in s_],'w-',lw=1)
    for k,(a,b) in enumerate(pairs):
        ax.plot([a[0],b[0]],[a[1],b[1]],'c--',lw=0.8); ax.add_patch(plt.Circle(a,22,color='c',fill=False)); ax.add_patch(plt.Circle(b,22,color='c',fill=False)); ax.text(a[0],a[1],'A%d'%(k+1),color='y',fontsize=7); ax.text(b[0],b[1],'B%d'%(k+1),color='y',fontsize=7)
    for w in lay['worm'][:4]: ax.add_patch(plt.Circle(w['p'],22,color='orange',fill=False))
    ax.add_patch(plt.Circle(lay['G'],26,color='lime',fill=False)); ax.add_patch(plt.Circle((450,360),40,color='gray'))
    ax.set_xlim(0,lay['wb'][2]); ax.set_ylim(648,0); ax.set_aspect('equal'); ax.set_facecolor('k'); ax.set_title('%s %s res=%d fr=%d'%(name,lay['wb'][2],o['res'][0],o['fr'][0]))
plt.tight_layout(); plt.savefig('_plot.png',dpi=70)
