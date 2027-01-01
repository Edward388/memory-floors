"""Which tables of the page are drawn for the machine of today (160 layers) and which stay at 332 layers, as counted before December 31, 2026."""
import io,contextlib,importlib
with contextlib.redirect_stdout(io.StringIO()):
    import ruler as R,nodram as N,v32 as V,inflash as IF,ruler_web as W,hbfsplit as HS,package as PK,mending as ME,onetable as OT
def fresh():
    with contextlib.redirect_stdout(io.StringIO()):
        for m in (N,V,IF,W,HS,PK,ME,OT): importlib.reload(m)
def now(): fresh(); return dict(v32=V.table(),ruler=W.ruler(),sizes=W.sizes(),speed=W.speed(),dearer=W.dearer(),five=W.five(),reading=W.reading(),hbf=HS.table(),hbfp=HS.pieces(),pack=PK.table(),near=PK.near())
def old():
    with R.at(332):
        fresh(); d=dict(v3=V.table(False),nodram=N.table(),money=W.money(),inf=IF.table(),flow=IF.flow(),mend=ME.table(),codes=ME.codes(),onetable=OT.table().strip()); g=now()
    fresh(); return d,g
