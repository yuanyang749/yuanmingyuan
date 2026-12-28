# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Weathered surface of the near fountain stones at Hanqiuguan."""
from studio import V, D, mat, mesh, sin
from mathutils import noise
import bmesh

def limestone(variant, surface):
    rock=bmesh.new()
    bmesh.ops.create_icosphere(rock,subdivisions=6,radius=1.)
    rock.verts.index_update()
    verts, colors=[], []
    for vertex in rock.verts:
        n=vertex.co
        q=n+V((variant*3.14,2.1,7.3))
        # Broad fluting, water-eroded seams and fine pitting.
        band=noise.fractal(V((2.3*q.x,2.3*q.y,.94*q.z)),.78,2.,5)
        ridge=noise.fractal(q*4.1,.85,2.,4)
        crack=max(0,1.-abs(band+.37*ridge)*6.4)**2
        pits=max(0,-ridge-.21)
        r=.972+.213*band+.093*ridge-.12*crack-.25*pits
        t=n*r
        verts.append((t.x+.106*t.z,t.y,t.z*.89+.061*sin(t.y*4.4)))
        moss=min(1.,max(0.,(noise.fractal(q*3.64,.72,2.,5)+.37*n.z+.38*crack-.04)*2.34))
        light=(.94+.36*band+.15*ridge-.47*crack-.52*pits)*(.71+.29*(n.z+1)*.5)
        stone=(.245,.225,.17)
        plant=(.079,.105,.029)
        colors.append(tuple(light*(a+(b-a)*moss) for a,b in zip(stone,plant))+(1.,))
    faces=[tuple(v.index for v in f.verts) for f in rock.faces]
    rock.free()
    return mesh('叠石 · 溶蚀',verts,faces,[surface],colors=colors,smooth=True)

def weather_stones():
    wet=mat('湿润湖石','ffffff',.365,12,.034,0,.62,vertex=True)
    forms={}
    for ob in D.objects:
        if ob.type!='MESH' or not ob.data.name.startswith('rock') or ob.location.xy.length>2.4:continue
        key=ob.data.name
        if key not in forms:forms[key]=limestone(len(forms),wet)
        ob.data=forms[key]
