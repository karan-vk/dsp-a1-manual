#!/usr/bin/env python3
"""Pad centre coordinates on the three package drawings (interpolated between end pads)."""
import json
def lin(a,b,n): return [round(a+(b-a)*i/(n-1)) for i in range(n)]
def main_cpu():
    P={}
    for i,x in enumerate(lin(924,1508,20)): P[1+i]=[x,1331]          # bottom, left->right
    for i,y in enumerate(lin(1271,684,20)): P[21+i]=[1576,y]          # right, bottom->top
    for i,x in enumerate(lin(1508,925,20)): P[41+i]=[x,614]           # top, right->left
    for i,y in enumerate(lin(684,1271,20)): P[61+i]=[866,y]           # left, top->bottom
    return P
def sub_cpu():
    P={}
    for i,y in enumerate(lin(589,1904,32)): P[1+i]=[1040,y]           # left, top->bottom
    for i,y in enumerate(lin(1904,589,32)): P[33+i]=[1460,y]          # right, bottom->top
    return P
def cdsp():
    P={}
    for i,x in enumerate(lin(781,1663,32)): P[1+i]=[x,1690]           # bottom, left->right
    for i,y in enumerate(lin(1573,680,32)): P[33+i]=[1765,y]          # right, bottom->top
    for i,x in enumerate(lin(1672,788,32)): P[65+i]=[x,600]           # top, right->left
    for i,y in enumerate(lin(682,1581,32)): P[97+i]=[700,y]           # left, top->bottom
    return P
if __name__=='__main__':
    for name,page,f in [('main',25,main_cpu),('sub',27,sub_cpu),('cdsp',29,cdsp)]:
        P=f(); json.dump([{'label':str(k),'at':v} for k,v in P.items()],open(f'/Users/karan-vijayakumar/Downloads/dsp-a1/work/tmp/T05-pads-{name}.json','w'))
