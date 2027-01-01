# adds a 6-layer black stackup to a saved board file: black.py in out
import sys
s=open(sys.argv[1]).read(); assert "(stackup" not in s
cu=[("F.Cu",.035),("In1.Cu",.0152),("In2.Cu",.0152),("In3.Cu",.0152),("In4.Cu",.0152),("B.Cu",.035)]
di=[("prepreg",.1),("core",.13),("prepreg",.1488),("core",.13),("prepreg",.1)]
o='(stackup\n(layer "F.SilkS" (type "Top Silk Screen") (color "White"))\n(layer "F.Paste" (type "Top Solder Paste"))\n(layer "F.Mask" (type "Top Solder Mask") (color "Black") (thickness 0.01))\n'
n6='"In3.Cu"' in s
if not n6: cu=[cu[0],cu[1],cu[2],cu[5]]; di=[("prepreg",.1),("core",.49),("prepreg",.1)]
for i,(l,t) in enumerate(cu):
    o+='(layer "%s" (type "copper") (thickness %g))\n'%(l,t)
    if i<len(di): o+='(layer "dielectric %d" (type "%s") (thickness %g) (material "FR4") (epsilon_r 4.4) (loss_tangent 0.02))\n'%(i+1,*di[i])
o+='(layer "B.Mask" (type "Bottom Solder Mask") (color "Black") (thickness 0.01))\n(layer "B.Paste" (type "Bottom Solder Paste"))\n(layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))\n(copper_finish "ENIG") (dielectric_constraints no))\n'
i=s.index("(setup")+6
open(sys.argv[2],"w").write(s[:i]+"\n"+o+s[i:])
