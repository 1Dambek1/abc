#!/usr/bin/env python3
import sys,math

def m(a):
    b=sorted(a)
    n=len(b)
    if n==0: return 0.0
    i=n//2
    return b[i] if n%2==1 else 0.5*(b[i-1]+b[i])

def p(a,pp):
    b=sorted(a)
    n=len(b)
    if n==0: return 0.0
    pos=(pp/100.0)*(n-1)
    lo=int(math.floor(pos))
    hi=int(math.ceil(pos))
    if lo==hi: return b[lo]
    return b[lo]+(pos-lo)*(b[hi]-b[lo])

def s(a,w=5):
    n=len(a); h=w//2
    o=[0.0]*n
    for i in range(n):
        l=max(0,i-h); r=min(n,i+h+1)
        o[i]=m(a[l:r])
    return o

def d(a):
    med=m(a)
    return m([abs(x-med) for x in a])

def u(a,med,th=6.0):
    n=len(a)
    r=[abs(a[i]-med[i]) for i in range(n)]
    sc=d(a)
    if sc<1e-12:
        q1=p(a,25); q3=p(a,75); iq=q3-q1
        if abs(iq)<1e-12:
            return [False]*n
        return [(a[i]<(q1-1.5*iq) or a[i]>(q3+1.5*iq)) for i in range(n)]
    return [ (r[i] > th*sc) for i in range(n)]

def interp(xi,xg,yg):
    n=len(xi); out=[0.0]*n
    if not xg:
        return out
    lastg=xg[-1]
    for p0 in xi:
        if p0<=xg[0]:
            out[p0]=yg[0]
        elif p0>=lastg:
            out[p0]=yg[-1]
        else:
            lo=0; hi=len(xg)-1
            while lo<hi:
                mid=(lo+hi)//2
                if xg[mid]<p0: lo=mid+1
                else: hi=mid
            j=lo
            if xg[j]==p0:
                out[p0]=yg[j]
            else:
                x0=xg[j-1]; x1=xg[j]; y0=yg[j-1]; y1=yg[j]
                t=(p0-x0)/(x1-x0)
                out[p0]=y0 + t*(y1-y0)
    return out

def v(a,mask):
    n=len(a); r=list(a)
    good=[i for i in range(n) if not mask[i]]
    if not good:
        val=m(a)
        return [val]*n
    yg=[r[i] for i in good]
    ip=interp(list(range(n)),good,yg)
    for i in range(n):
        if mask[i]:
            r[i]=ip[i]
    return r

def w(row):
    x=[float(z) for z in row]
    n=len(x)
    m1=s(x,5)
    mk=u(x,m1,6.0)
    if sum(1 for t in mk if t)>0.25*n:
        q1=p(x,25); q3=p(x,75); iq=q3-q1
        if iq>0:
            mk=[ mk[i] or (x[i]<(q1-1.5*iq) or x[i]>(q3+1.5*iq)) for i in range(n)]
    xf=v(x,mk)
    m2=s(xf,3)
    a=0.25
    xo=[(1-a)*xf[i]+a*m2[i] for i in range(n)]
    for i in range(n):
        if xo[i] < -1e4: xo[i] = -1e4
        if xo[i] >  1e4: xo[i] =  1e4
    return xo

def main():
    d=sys.stdin.read().strip().split()
    if not d: return
    it=iter(d)
    try:
        n=int(next(it)); m0=int(next(it))
    except StopIteration:
        return
    rs=[]
    for _ in range(n):
        r=[]
        for _ in range(m0):
            try:
                r.append(next(it))
            except StopIteration:
                r.append("0.0")
        rs.append(r)
    out=[]
    for r in rs:
        try:
            out.append(w(r))
        except:
            out.append([float(z) for z in r])
    fmt="{:.6f}"
    o=sys.stdout.write
    for r in out:
        o(" ".join(fmt.format(float(v)) for v in r) + "\n")

if __name__=="__main__":
    main()
