import numpy as np, sim8b as S, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sys
def plot(lay, wins, out):
    fig,ax=plt.subplots(figsize=(11.52,6.48)); ax.set_xlim(0,1152); ax.set_ylim(648,0); ax.set_aspect('equal'); ax.set_facecolor('#0b1020')
    for h in lay['bh']: ax.add_patch(plt.Circle(h,300,fill=False,color='m',ls='--')); ax.add_patch(plt.Circle(h,24,color='m'))
    for p in lay.get('planets',[]):
        b,r,_,_=S.PLANET[p['cls']]; ax.add_patch(plt.Circle(p['p'],r,fill=False,color='c',ls='--')); ax.add_patch(plt.Circle(p['p'],b,color='c'))
    ax.add_patch(plt.Circle(lay['G'],26,color='g')); ax.add_patch(plt.Rectangle((690,570),438,62,fill=False,color='w'))
    if lay.get('star'): ax.add_patch(plt.Circle(lay['star'],16,color='y'))
    A=[w[0] for w in wins]; B=[w[1] for w in wins]
    o=S.run(lay,A,B,trace=True,maxf=900)
    for i,(a,b) in enumerate(wins):
        xs=[t[0][i] for t in o['tr']]; ys=[t[1][i] for t in o['tr']]; k=o['fr'][i] or len(xs)
        ax.plot(xs[:k],ys[:k],label=f'{a}-{b} res{o["res"][i]}')
        th=[j for j in range(min(k,len(xs))) if a<=j<b]
        if th: ax.plot([xs[j] for j in th],[ys[j] for j in th],'r',lw=4)
    ax.legend(); fig.savefig(out,dpi=60)
if __name__=='__main__':
    lay=dict(ship=(140,120),v0=(200,0),fuel=0.5,vmax=1200,bh=[(680,270)],planets=[dict(p=(400,480),cls=1)],G=(140,440))
    plot(lay,[(0,0),(0,30),(60,90),(95,125),(122,152),(150,180)],__import__('tempfile').gettempdir()+'/p8.png')
