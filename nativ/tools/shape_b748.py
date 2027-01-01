# Shape, physics and paint of flugzeuge/b748.flugzeug, measured from Boeing's D6-58326-3 rev. E (sections 2.2, 2.3, 2.5, 2.7, 4.4, 9.1). Usage: python3 shape_b748.py <out.flugzeug> <cockpit.txt from cockpit_b748.js>. Overwrites the file: edit the .flugzeug by hand OR here.
import math
o=[];P=o.append
def R(*a): P('  '+' '.join(('%.4f'%v).rstrip('0').rstrip('.') if isinstance(v,float) else str(v) for v in a))
D=lambda d:round(d-35.7,3)
lerp=lambda a,b,t:a+(b-a)*t
# x, height, distance of leading and trailing edge from the nose, thickness, camber, twist
W=[(0,-1.66,20.5,38.2,.136,.012,3.2),(2.6,-1.36,21.7,39.05,.118,.012,2.8),(2.95,-1.32,22.85,39.17,.122,.012,2.8),(3.25,-1.28,23.6,39.27,.126,.013,2.8),(3.6,-1.24,24.35,39.39,.129,.013,2.7),(4,-1.20,25.05,39.52,.131,.014,2.7),(4.4,-1.16,25.6,39.65,.131,.014,2.6),(4.8,-1.11,26.07,39.78,.131,.014,2.6),(10.5,-.52,31.2,41.67,.110,.017,1.5),(12,-.35,32.54,42.29,.107,.018,1.3),(14,-.12,34.32,43.32,.102,.018,1.1),(22,.84,41.4,47.84,.092,.02,.2),(31,1.98,49.43,53.16,.085,.02,-1.1),(31.8,2.08,50.27,53.7,.083,.02,-1.2),(32.6,2.18,51.45,54.22,.08,.018,-1.3),(33.4,2.29,52.85,54.8,.077,.016,-1.4),(33.9,2.35,53.83,55.17,.072,.015,-1.5),(34.2,2.39,54.6,55.34,.065,.012,-1.5)]
W=[(x,y,D(a),round(b-a,3),t,c,w) for x,y,a,b,t,c,w in W]
def wing(x):
    for a,b in zip(W,W[1:]):
        if x<=b[0]: break
    t=(x-a[0])/(b[0]-a[0]); return [lerp(p,q,t) for p,q in zip(a,b)]
P('part body');P('# z, half width, top, bottom, height of the widest point, roundness, upper lobe: half width, middle, top of the lower lobe')
P('hull H 30 seg=72 crease=.3 curve=cubic step=.35,1.1,-18.8,-12')
# distance from the nose, half width, top, bottom, widest point; heights count from the main deck floor, 5.02 m above the ground
H=[(0,.02,.70,.66,.68),(.02,.13,.83,.55,.68),(.05,.21,.90,.47,.68),(.12,.33,1.03,.34,.68),(.25,.49,1.20,.16,.69),(.5,.71,1.43,-.06,.69),(.75,.90,1.62,-.23,.70),(1,1.05,1.78,-.38,.70),(1.5,1.29,2.09,-.65,.71),(2,1.49,2.36,-.90,.72),(2.5,1.66,2.60,-1.11,.73),(3,1.81,2.83,-1.29,.73),(3.5,1.94,3.06,-1.45,.74),(4,2.06,3.32,-1.59,.74),(4.5,2.17,3.67,-1.72,.75),(5,2.275,4.08,-1.84,.75),(5.5,2.37,4.45,-1.95,.76),(6,2.46,4.71,-2.05,.76),(6.5,2.55,4.86,-2.14,.77),(7,2.63,4.95,-2.22,.77),(8,2.755,5.03,-2.35,.78),(9,2.85,5.07,-2.47,.79),(10,2.94,5.09,-2.56,.80),(12,3.13,5.09,-2.68,.80),(14,3.23,5.09,-2.74,.80),(17,3.25,5.09,-2.77,.80),(24,3.25,5.09,-2.77,.80),(26,3.25,4.95,-2.77,.80),(28,3.25,4.79,-2.77,.80),(30,3.25,4.59,-2.77,.80),(32,3.25,4.34,-2.77,.80),(33.5,3.25,4.17,-2.77,.80),(34.6,3.25,4.09,-2.77,.80),(35.6,3.25,4.055,-2.77,.80),(36.6,3.25,4.05,-2.77,.80),
  (48,3.25,4.05,-2.77,.80),(50,3.25,4.05,-2.70,.80),(52,3.25,4.05,-2.53,.82),(54,3.23,4.05,-2.27,.88),(56,3.16,4.05,-1.94,.99),(58,3.03,4.05,-1.53,1.17),(60,2.845,4.06,-1.11,1.40),(62,2.585,4.08,-.68,1.66),(64,2.24,4.10,-.25,1.92),(66,1.88,4.14,.17,2.16),(68,1.52,4.19,.58,2.39),(70,1.16,4.24,1.01,2.63),(72,.80,4.25,1.45,2.85),(73,.62,4.24,1.68,2.96),(73.5,.51,4.16,1.90,3.04),(73.9,.40,3.98,2.22,3.12),(74.12,.29,3.76,2.58,3.18),(74.22,.20,3.58,2.84,3.22)]
# upper deck: distance, half width of its circle, height of its centre; the lower lobe is a circle of 3.25 m around .80, the upper one of 2.43 m around 2.66
U=[(1,.80,.98),(2,.88,1.48),(3,.98,1.85),(4,1.12,2.20),(5,1.36,2.72),(6,1.64,3.07),(7,1.87,3.08),(8,2.04,2.99),(10,2.24,2.85),(13,2.40,2.69),(16,2.43,2.66),(24,2.43,2.66),(36.6,3.25,.80)]
def upper(d,top):
    if d<1 or d>=36.6: return 0,0
    if d>24: k=(5.09-top)/1.04; return 2.43+.82*k,2.66-1.86*k
    for a,b in zip(U,U[1:]):
        if d<=b[0]: break
    t=(d-a[0])/(b[0]-a[0]); return lerp(a[1],b[1],t),lerp(a[2],b[2],t)
H=[(d,hw,t,b,m,*upper(d,t),min(m+hw,t) if d<36.6 else t) for d,hw,t,b,m in H]
for d,hw,t,b,m,uh,uc,lt in H: R(D(d),hw,t,b,m,0,uh,uc,lt)
P('tube 3 seg=14');R(0,3.20,38.3,.22);R(0,3.21,38.58,.21)
P('# belly fairing: name, material, z from, to, height, half width, half height');P('bulge B 31 -16.2 10.9 -1.45 3.50 1.60 round=.30 box=.66 n=44 seg=48 crease=.2')
P('# distance from the centre, height, leading edge, chord, thickness, camber, twist');P('wing W')
for r in W: R(*r)
P('wing T');R(0,2.27,D(62.86),9.76,.11,0,0);R(10.995,3.75,D(73.0),2.5,.095,0,0)
P('fin F');R(3.6,0,D(59.75),12.29,.10,0,0);R(14.15,0,D(72.25),4.0,.095,0,0)
P('fin V # curved foot of the fin');[R(y,0,D(d),D(e)-D(d),t,0,0) for y,d,e,t in((3.9,57.6,63.4,.10),(4.1,58.9,63.6,.115),(4.35,59.95,63.8,.13),(4.7,60.85,64.1,.15),(5.05,61.5,64.4,.16),(5.4,61.95,64.7,.165))]
P('both')
for a,b,n,c1 in((2.2,3.4,12,.76),(3.4,10.9,30,.71),(10.9,13.3,3,.74),(13.3,22.9,8,.71),(22.9,25,2,.74),(25,31,6,.73)): P(f'skin W {a} {b} {n} .035 {c1} 31')
P('skin W 22.9 25 2 .735 1 31');P('skin W 31 34.2 14 0 1 31')
P('skin W 4.8 31 26 0 .045 34 # bright leading edge');P('skin W 2.2 4.8 16 0 .045 31')
E=((11.93,-2.42,1.15),(21.18,-1.32,9.76)) # inlets 27.25 and 35.86 m behind the nose
def pylon(ex,ey,ez):
    P(f'loft 31 at={ex},0,0 caps=3 crease=.7 # pylon'); w=wing(ex); z0,z1=ez-7.8,w[2]+w[3]*.62
    for i in range(17):
        k=i/16; z=lerp(z0,z1,k); c=(z-w[2])/w[3]
        top=lerp(ey+1.56,w[1]+.10,min(1,max((z-z0)/(w[2]+.6-z0),0))**1.25) if c<.06 else w[1]-.03*w[3]
        bot=ey+lerp(1.22,1.0,k) if z<ez-4.2 else lerp(ey+1.05,w[1]-.10*w[3]*.6-.25,min(1,(z-(ez-4.2))/(z1-(ez-4.2))))
        bot=min(bot,top-.06); hw=.30*math.sin(math.pi*min(max(k*.93+.05,0),1))**.7+.02
        R(-hw*.8,bot,z,hw*.8,bot,z,hw,(top+bot)/2,z,hw*.85,top,z,0,top+.05,z,-hw*.85,top,z,-hw,(top+bot)/2,z)
for e in E: pylon(*e)
for x,L,r in((6.1,6.0,.36),(9.0,5.6,.34),(15.1,5.0,.30),(18.5,4.7,.28)):
    w=wing(x); z0=w[2]+w[3]*.56; P(f'rings 31 at={x},{w[1]-.045*w[3]-.1:.3f},0 seg=14 # flap track')
    for i in range(13):
        k=i/12; q=r*math.sin(math.pi*min(max(k,.01),.99))**.62; R(z0+k*L,0,-.10*k,q*.95,q)
P('tube 12/13');R(33.75,2.33,17.95,.07);R(33.95,2.36,18.4,.07)
P('tube 4 seg=5 # static dischargers')
R(28,1.56,15.55,.012);R(28,1.54,15.9,.006)
P('skin T .2 10.995 10 0 .72 31');P('skin T .8 10.9 6 0 .05 34');P('skin T 9.45 10.995 3 .715 1 31');P('end')
P('skin F 3.6 14.15 12 0 .665 35');P('skin F 4.6 14.1 6 0 .05 35');P('skin F 13.0 14.15 2 .66 1 35');P('skin F 3.6 4.37 2 .66 1 35');P('skin V 3.9 5.4 12 0 1 35')
for z,y in((-22.5,5.06),(-14,5.06),(6.5,4.02)): P('foils 1 0 1 upright=1 # antenna');R(0,y,z,.55,.12);R(0,y+.42,z+.3,.26,.1)
P('rings 1 seg=20 crease=.3 # satellite dome')
for i in range(11):
    k=i/10; q=math.sin(math.pi*min(max(k,.01),.99))**.5; R(9.5+k*3.6,0,3.98,.75*q,.30*q)
P('tube 12');R(0,4.70,-7,.13);R(0,4.88,-7,.13);P('tube 12');R(0,-3.02,1.5,.13);R(0,-3.17,1.5,.13)
P('both')
P('part fa% # inner flap: two slotted segments');P('skin W 3.45 10.85 7 .70 .915 31 nose=.05');P('hinge fa% W 3.45 10.85 .71')
P('part fb%');P('skin W 3.45 10.85 7 .885 1 31 nose=.03');P('hinge fb% W 3.45 10.85 .90')
P('part fc% # outer flap');P('skin W 13.35 22.85 8 .70 1 31 nose=.05');P('hinge fc% W 13.35 22.85 .71')
P('part ai% # inner aileron');P('skin W 10.95 13.25 3 .74 1 31 nose=.05');P('hinge ai% W 10.95 13.25 .745')
P('part ao% # outer aileron');P('skin W 25.05 30.95 6 .73 1 31 nose=.05');P('hinge ao% W 25.05 30.95 .735')
P('part ka% # Krueger flaps: folded below the leading edge');P('spoilers W .03 .125 34 under=1');[R(a,b) for a,b in((4.8,6.8),(6.85,9.1),(9.15,10.7))];P('hinge ka% W 4.8 10.7 .03')
P('part kb%');P('spoilers W .03 .15 34 under=1');[R(a,b) for a,b in((12.8,15.3),(15.35,17.6),(17.65,19.8))];P('hinge kb% W 12.8 19.8 .03')
P('part kc%');P('spoilers W .03 .16 34 under=1');[R(a,b) for a,b in((21.9,24.3),(24.35,26.7),(26.75,29.0),(29.05,30.9))];P('hinge kc% W 21.9 30.9 .03')
P('part sp%');P('spoilers W .59 .70 36');[R(a,b) for a,b in((4.2,6.4),(6.45,8.6),(8.65,10.8),(13.5,15.8),(15.85,18.1),(18.15,20.4),(20.45,22.6))];P('hinge sp% W 4.2 22.6 .59 top=13')
P('part el%');P('skin T .9 9.42 8 .73 1 31 nose=.06');P('hinge el% T .9 9.42 .735')
def engine(n,x,y,z):
    A=f'at={x},{y},{z}'
    P(f'part eng{n}%')
    def L(m,rows,extra=''):
        P(f'lathe {m} {A} seg=54{extra}');[R(a,b) for a,b in rows]
    L(4,[(-9.42,1.335),(-9.54,1.36),(-9.60,1.41),(-9.57,1.47),(-9.42,1.54),(-9.2,1.585)]);L(33,[(-9.2,1.585),(-8.8,1.63),(-8.2,1.672),(-7.6,1.685),(-7.0,1.68),(-6.55,1.66)]);L(37,[(-9.42,1.335),(-9.0,1.315),(-8.3,1.325),(-7.9,1.34)]);L(3,[(-7.82,1.34),(-7.72,.45)])
    L(4,[(-5.0,1.06),(-4.5,1.05),(-3.9,.95),(-3.25,.79)],' chevron=.13,18');L(3,[(-3.36,.77),(-3.9,.75)]);L(4,[(-3.9,.55),(-3.3,.47),(-2.6,.27),(-1.95,.06),(-1.87,.005)]);L(3,[(-4.62,1.27),(-5.3,1.05)])
    P(f'part rev{n}%');L(33,[(-6.54,1.66),(-6.0,1.625),(-5.4,1.545),(-4.8,1.43),(-4.28,1.30)],' chevron=.20,18');L(3,[(-4.5,1.32),(-4.55,1.28),(-6.4,1.40)])
for n,e in zip('ab',E): engine(n,*e)
for n in 'ab':
    P(f'part fan{n}%');
    if n=='a': P('# wide, curved blades of the GEnx: radius, angle and z of the leading edge, angle and z of the trailing edge')
    P('fan 38 18')
    for r,a,z,b,zz in((.42,0,-.20,.34,.16),(.62,.05,-.20,.36,.14),(.82,.11,-.19,.39,.12),(1.0,.15,-.17,.42,.10),(1.16,.17,-.13,.44,.09),(1.32,.15,-.06,.45,.09)): R(r,a,z,b,zz)
    P('lathe 39 seg=28 crease=.45');[R(a,b) for a,b in((-.74,.004),(-.66,.12),(-.5,.24),(-.3,.35),(-.1,.43))];P('uvxy')
# gears: wing gear (inwards), body gear (forwards); 7.74, 35.87 and 38.94 m behind the nose, 10.99 and 3.83 m apart
SZ=0
def Rz(x,y,z,r): R(x,y,round(z+SZ,3),r)
def bogie(part,x,z):
    P(f'part {part}w%');
    for dz in(-.735,.735):
        for dx in(-.56,.56): P(f'wheel {dx} -4.64 {z+dz:.3f} .66 .50 at={x},0,0')
SZ=-.255
P('part gw%');P('tube 1 seg=14');Rz(5.5,-1.5,.35,.20);Rz(5.5,-3.9,.42,.19);P('tube 4 seg=14');Rz(5.5,-3.5,.41,.13);Rz(5.5,-4.64,.42,.13);P('tube 1 seg=10');Rz(5.5,-2.7,.40,.09);Rz(3.2,-1.9,.40,.08);P('tube 1');Rz(5.5,-2.4,.45,.07);Rz(5.3,-1.6,2.1,.07)
P('tube 4 seg=10 at=5.5,0,0');Rz(0,-4.60,-.36,.13);Rz(0,-4.60,1.2,.13)
for dz in(-.315,1.155): P('tube 4 at=5.5,0,0');Rz(-.6,-4.64,dz,.085);Rz(.6,-4.64,dz,.085)
P('tube 4 seg=6');Rz(5.5,-3.3,.72,.04);Rz(5.5,-3.85,.98,.04);Rz(5.5,-4.2,.60,.04)
P('box 31 6.02 -2.75 .095 .04 2.0 1.5');[ (P('tube 4 seg=6'),Rz(5.5,y,.38,.03),Rz(6.0,y,.36,.03)) for y in(-2.2,-3.3)]
bogie('gw',5.5,.165)
SZ=-.215
P('part gb%');P('tube 1 seg=14');Rz(1.92,-1.6,3.3,.20);Rz(1.92,-3.9,3.45,.19);P('tube 4 seg=14');Rz(1.92,-3.5,3.42,.13);Rz(1.92,-4.64,3.45,.13);P('tube 1 seg=10');Rz(1.92,-2.9,3.38,.08);Rz(1.92,-1.9,1.6,.08);P('tube 4 seg=10 at=1.92,0,0');Rz(0,-4.60,2.67,.13);Rz(0,-4.60,4.23,.13)
for dz in(2.715,4.185): P('tube 4 at=1.92,0,0');Rz(-.6,-4.64,dz,.085);Rz(.6,-4.64,dz,.085)
P('tube 4 seg=6');Rz(1.92,-3.3,3.72,.04);Rz(1.92,-3.85,3.98,.04);Rz(1.92,-4.2,3.62,.04)
bogie('gb',1.92,3.235)
P('# doors follow the hull, dark bays sit just below it: x from, to, z from, to, distance, material, thickness')
for a in('part dm%|door B .10 1.75 -1.85 1.65 .025 31 .06','part holeM%|door B .12 1.72 -1.8 1.6 .013 3 0','part db%|door B .95 2.9 1.8 5.0 .025 31 .06','part holeB%|door B .97 2.87 1.85 4.95 .013 3 0','part dF%|door H .015 .72 -31.0 -27.6 .02 31 .04','part holeF%|door H 0 .70 -30.95 -27.6 .010 3 0','part dA%|door H .015 .60 -27.55 -26.3 .02 31 .04','part holeA%|door H 0 .58 -27.55 -26.35 .010 3 0'): o.extend(a.split('|'))
P('end')
P('part plug # dark filling inside the slots of the rudders');P('skin F 4.4 12.95 9 .61 .75 3 thin=.74');P('both');P('skin T 1.0 9.4 7 .66 .79 3 thin=.74');P('skin W 25.1 30.9 5 .67 .78 3 thin=.78');P('skin W 11.0 13.2 2 .68 .79 3 thin=.78');P('end')
P('part ra # rudder, lower and upper half');P('skin F 4.4 7.0 5 .675 1 35 nose=.06');P('hinge ra F 4.4 7.0 .68');P('part rb');P('skin F 7.05 12.95 7 .675 1 35 nose=.06');P('hinge rb F 7.05 12.95 .68')
SZ=-.06
P('part ng');P('tube 1 seg=14');Rz(0,-1.5,-27.55,.16);Rz(0,-4.05,-27.9,.15);P('tube 4 seg=12');Rz(0,-3.6,-27.83,.10);Rz(0,-4.67,-27.9,.10);P('tube 1');Rz(0,-3.4,-27.8,.07);Rz(0,-1.9,-26.1,.07);P('box 14 0 -2.75 -28.14 .5 .2 .1');P('tube 4');Rz(-.5,-4.67,-27.9,.075);Rz(.5,-4.67,-27.9,.075);P('tube 4 seg=6');Rz(0,-3.5,-27.62,.03);Rz(0,-4.0,-27.45,.03);Rz(0,-4.4,-27.75,.03)
P('part nw');P('wheel -.42 -4.67 -27.96 .63 .46');P('wheel .42 -4.67 -27.96 .63 .46')
head='''# Boeing 747-8 Intercontinental - Flugzeugdatei für den Flugsimulator Nordhaven. Aufbau der Datei: FORMAT.md
# Length, span, height, wing area, sweep, hull width, wheelbase, engine data, weights, VMO/MMO and approach speed are published figures.
# Outline, cross-section, doors, gear, engines and tail surfaces: measured from Boeing D6-58326-3 rev. E (January 2026). Estimated: aerodynamic coefficients. Flap limits come from flash cards only.
[info]
id b748
name "Boeing 747-8"
type jet                # propeller or jet
displays boeing         # analog, airbus or boeing

[physics]               # metres, kilograms, newtons, degrees, knots where named
S 554                   # wing area, span, mean chord, aspect ratio, efficiency
b 68.4
c 9.0
AR 8.45
e 0.82
emptyMass 257000        # empty 220,128 kg plus passengers and freight for a short trip
crew 0
fuelMax 191565
fuel0 32000
Ixx 2.9e7               # moments of inertia: roll, pitch, yaw
Iyy 5.4e7
Izz 8.0e7
flaps 0 1 5 10 20 25 30
flapnames UP 1 5 10 20 25 30
flapRate 1.1
vfe 365 285 265 245 235 210 185
hgt 5.02                # height of the reference point with the wheels just touching, and resting on its gear
rideY 5.0
penMax 1.10             # gear: longest travel, stiffening, strongest force, fastest touchdown in m/s
penNl 0.60
fnMax 7e6
vnMax 5.0
gMax 4.0
gMin -1.8
vmax 405
vmo 365
wheelR 0.66
steerMax 65
steerHi 0.07
steerV 4 32
hullAgl 40
T0 296000               # GEnx-2B67, one engine
wheel 0 -5.30 -27.96 5.2e5 1.1e5 steer       # x, y, z, spring, damper
wheel -5.5 -5.30 .165 1.75e6 4.2e5 brake
wheel 5.5 -5.30 .165 1.75e6 4.2e5 brake
wheel -1.92 -5.30 3.235 1.75e6 4.2e5 brake
wheel 1.92 -5.30 3.235 1.75e6 4.2e5 brake
touch "Bug" 0 .4 -35.3                     # points that may touch the ground
touch "Heck" 0 -1.75 21.3
touch "linke Tragfläche" -33.8 2.0 18.6
touch "rechte Tragfläche" 33.8 2.0 18.6
touch "linkes Triebwerk" -11.93 -4.1 -6.5
touch "rechtes Triebwerk" 11.93 -4.1 -6.5
touch "linkes Triebwerk" -21.18 -3.0 2.1
touch "rechtes Triebwerk" 21.18 -3.0 2.1
touch "Rumpf" 0 -2.75 -20
touch "Rumpf" 0 -3.07 2
touch "Kabine" 0 5.09 -16
touch "Leitwerk" 0 14.1 39
yoke 1                  # 0 fly-by-wire with protections (Airbus), 1 yoke
engines 4 1.02 1 .985 1.01                  # number, small differences in spool-up
mref 287000             # reference mass for the speeds below
gdot 227                # best speed without flaps
toflap 22
landflap 24
amax 14.0 16.5 17.0 17.0 16.5 16.0 15.5     # per flap step: highest angle of attack, lift coefficient, speed, more lift, more drag, stall angle
cls 1.28 1.50 1.72 1.84 2.0 2.1 2.19
man 250 207 187 167 157 152 147
dcl 0 .12 .40 .58 .82 .98 1.14
dcd 0 .003 .010 .016 .027 .038 .050
astall 17.0 19.6 20.2 20.2 19.6 19.2 18.8
tear 1.6                # over how many degrees the flow tears off, by how many the two sides differ,
drop .8
warn 4                  # how many degrees below amax the stall warning comes
st 132                  # tailplane: area, arm, lift slope, elevator effect, incidence, height
xt 31
clt 3.7
tau .50
it 1.0
tz -2.4
xf 30                   # fin
zf 7.5
sf 80
clf 2.6
tauf .45
eleup 23                # controls
eledn 17
elerate 36
ailk .046
aildamp .42
ailrate 2.0
rollrate 11
adverse .003
rudmax 25
rudv 150
tailstrike 10.2
geartime 13
sbfull 1
idle 22                 # engines
idleair 28
idleapp 6
n1max 101
spool 14
ram .035
lapse1 1.28
lapse2 .75
ff0 420
ff1 5700
thrustarm 1.7
revk .42
revn1 72
fanrate .30
lift 4.95               # wing
inc 2.6
wash 3.0
flapspan .67
cmw .07
cmf .13
wx .20
wz 1.0
geh 2.9
spl .55
sbl .30
sbd .045
spd .11
cd0 .0068
cdp .0085
cdgear .014
mdd .845
mdk 22
cyb .30
cma .80
cnb .13
clb .06
clbl .06
dragz 260
dragy 110
dampr 1.3e6
dampq 1.3e6
epsk .060
epsl 31
vsel 365                # autopilot and limits
mmo .90
vclimb 330
mcruise .855
vle 320
vlo 270
vrot 155
brakelo 1.6
brakemed 2.7
fuellow 8000
flare 24                # height in m where the autopilot starts to flare

[start]
cruiseV 254
cruisePit 2.2
cruiseThr .78
cruiseN1 86
cruiseAlt 36000
airV 160
airPit 3
airThr .45
airN1 62
autoV 134
finalV 172
finalFlaps 4
finalThr .32
finalN1 52
toFlaps 4
vr 150

[lights]
landing 0 -2.8 -28.1
wingtip 33.9 2.36 18.3
tail 0 3.22 38.65
beacon 0 4.95 -7
beacon 0 -3.25 1.5
power 4.2

[effects]
exhaust -11.93 -2.42 -2.1
exhaust 11.93 -2.42 -2.1
exhaust -21.18 -1.32 6.5
exhaust 21.18 -1.32 6.5
nozzle .85
contrail -11.93 -2.42 -2.1
contrail 11.93 -2.42 -2.1
contrail -21.18 -1.32 6.5
contrail 21.18 -1.32 6.5
contrailwidth 1.55
flapvortex -22.9 .75 12.3
flapvortex 22.9 .75 12.3
tipvortex -34.1 2.38 19.5
tipvortex 34.1 2.38 19.5
vortexspan 53.6

[sound]                 # sound of the fan: blade frequency at full power, rotation; four big slow fans hum lower than the A320's
fan 1050
buzz 44
low .75
cockpit 70              # dBA, engines at take-off power. 747-400, whole flights: 74 to 79 dBA (Lower and Bagshaw); outside an estimate from thrust
outside 105             # dBA at 75 m
wind 75                 # dBA in the cockpit at 250 kt
wall 32                 # dB that the cockpit keeps out
front 6                # dB that the fan, loudest to the front, is below the jet, loudest to the rear (estimate)
fans 58                 # dBA, air conditioning and cooling of the instruments (estimate)
volume 1.35             # engines without "Realistische Lautstärke", A320: 1

[view]
shadow 46
near .05
far 140
ambient .70
scale 6.9
size 76
debris 1.9

[paint]
colour .012 .045 .14
colour2 .80 .30 .02
title NORDHAVEN
registration D-ABNH
windows .508 .99 .137 .194         # distance, height, half width, half height
windowrow -34 24.3 .10            # from, to, corner radius
upperwindows 3.64 -26.32 -9.7 1     # upper deck: height, from, to, 1 = on
doors .56 .965 .97 1.02              # half width, half height, height of the middle, height of the small window
doorz -26.2 -12.8 -1 10.6
doorz2 25.1 10000 -20.43 3.66        # fifth door, spare, door of the upper deck: z and height
tailband -1.35 .3 23.4 1.1          # grey below this height; coloured tail: height, z, slope of its edge
stripe -1.55 -.65                   # stripe in the second colour in front of it
titlebox -24.4 -11.4 1.62 2.98      # lettering: z from, to, height from, to
regbox 14.2 18.2 1.72 2.62
cockpit -29.3 -29.7 3.72 4.17       # windscreen: only in front of z, middle, lower and upper edge
panes1 .035 .62 .66 1.16            # panes as angles from the nose
panes2 1.21 1.74 -.06 .03
nose -28 -34.66                    # hull hidden in front of z when sitting inside, edge of the radome
seams -23.4 -9.5 7.2 17.8
nacelle -6.545 -8.75 .07            # seam and coloured stripe, measured like engine1
emblem 20.5 -4.5 16.0 17.0          # rings on the fin: middle z, height, radii
emblem2 17.5 17.9 99 36.6           # white ring, coloured tip of the sharklet above this height, soot of the APU from z
soot 5 7 12 24
engine1 11.93 -2.42 1.15 16.5           # x, y, z of the inner engine, beyond this distance the outer one counts
engine2 21.18 -1.32 9.76 1
hull1 -35.6 .68 .20                # simplified bodies for the reflections: hull as cones (z, height, radius)
hull2 -33.2 .74 1.66
hull3 -23.5 .72 3.15
hull4 14 .72 3.24
hull5 27 1.75 2.38
hull6 38.4 3.2 .36
hump1 -31.2 2.4 1.15
hump2 -26 2.86 2.21
hump3 -8 2.5 2.42
belly1 -3.4 -3.05 -12.5
belly2 3.4 -.6 7.5
wing1 .1185 -1.75 .42               # slope, height at the centre, half thickness
wing2 3.2 12 33.8                 # x from, kink, to
wing3 -13.95 .891 16.4 9.75           # leading edge at the centre, sweep, chord at the centre and at the kink
wing4 2.6 34                        # chord at x
tail1 .1346 2.27 .25
tail2 .8 0 11
tail3 27.16 37.3 9.76 2.5
fin1 3.6 10.55 24.05 36.55
fin2 12.29 4
cowlz -9.60 -8.0 -6.55 -4.35
cowlr 1.50 1.68 1.66 1.31
core -4.6 1.05 -3.25 .79
pylon -7.6 2.2 1.25 1.85
engfar 130
panelcolour .205 .182 .150 1        # brown-grey Boeing panels, dark frames
plasticcolour .125 .112 .095 1

[cabin]                 # seen from outside through the windows (without this section they are only painted)
colour .050 .052 .095   # seats
deck main -34 26 floor=.005 ceil=2.45 wall=.15 bins=.62 centre=.85   # z from, to; floor, ceiling, lining this far inside the hull, depth of the lockers, half width of those in the middle
deck upper -28.1 -8.6 floor=2.695 ceil=4.78 wall=.12 bins=.42
seats main -31.5 24.5 at=-2.33,3,0,4,2.33,3 every=1.5 shift=.25 back=.93 width=.47   # z from, to; blocks: middle x, seats; one row per so many windows, place between two windows
seats upper -25.5 -9.4 at=-1.28,2,1.28,2 every=2 shift=0 back=.93 width=.56

[pilots]                # seen from outside only: seat point (pan meets back rest) x y z; lean of the back, height of the eyes above the pan, hands and heel from there
pilot -.55 3.19 -29.90 headset tie shortsleeves lean=10 eye=.75 left=-.17,.20,-.76 feet=.12,-.40,-.98 hair=#6a665f
pilot .55 3.19 -29.90 headset tie shortsleeves lean=10 eye=.75 look=16 left=-.17,.20,-.76 right=.17,.20,-.76 feet=.12,-.40,-.98 skin=#8d5a3c hair=#17120f

[crash]                 # part, hangs on, centre, half size, mass, speed in m/s at which it breaks off
radius 3.2
shatter 26
part mid - 0 .4 -2 3.2 3.4 13 78000 11
part nose mid 0 .8 -24.5 3 3.4 9.5 34000 10.5 wear=900
part aft mid 0 1.2 18.5 3 2.4 7.5 30000 8.5 wear=900
part tail aft 0 7.5 32 .7 6 6 13000 9
part hsL tail -6 3 33 5 .5 3 3500 5
part hsR tail 6 3 33 5 .5 3 3500 5
part wL mid -8 -1.2 -.5 4.6 .7 5.5 20000 10.5 fuel=.34 wear=1500
part wR mid 8 -1.2 -.5 4.6 .7 5.5 20000 10.5 fuel=.34 wear=1500
part oL wL -23.5 1 8.5 9.8 .5 3.5 7500 5.5 fuel=.16 wear=160
part oR wR 23.5 1 8.5 9.8 .5 3.5 7500 5.5 fuel=.16 wear=160
part eL wL -11.93 -2.42 -5.2 1.7 1.7 3 6800 5 wear=130 engine
part eR wR 11.93 -2.42 -5.2 1.7 1.7 3 6800 5 wear=170 engine
part fL oL -21.18 -1.32 3.4 1.7 1.7 3 6800 5 wear=130 engine
part fR oR 21.18 -1.32 3.4 1.7 1.7 3 6800 5 wear=150 engine
part gL wL -5.5 -3.8 .4 1 1.6 1.4 5000 5 wear=1e9 gear
part gR wR 5.5 -3.8 .4 1 1.6 1.4 5000 5 wear=1e9 gear
part bL mid -1.9 -3.9 3.4 1 1.5 1.4 5000 5 wear=1e9 gear
part bR mid 1.9 -3.9 3.4 1 1.5 1.4 5000 5 wear=1e9 gear
part gN nose 0 -4 -27.9 .6 1.4 .8 2500 4.6 wear=1e9 gear
take e% enga reva fana  # which piece of the wreck a triangle belongs to: first match wins, x counts from the centre
take f% engb revb fanb
take g% gw
take b% gb
take gN ng nw
take w% f a k sp x=0,14 jag=.5
take o% f a k sp
take hs% el
take tail ra rb
take hs% * x=1.9,99 y=1.9,99 z=27,99
take w% * x=3.4,14 z=-99,20 jag=.5
take o% * x=3.4,99 z=-99,22
take tail * z=27,99 jag=.5
take tail * y=4.1,99 z=20,99
take nose * z=-99,-15.5 jag=.5
take aft * z=11.5,99 jag=.5
take mid *
'''
move='''
[move]
curve lead flapdeg 0 0 5 1
curve fowler flapdeg 0 0 5 .35 20 .85 30 1
curve slot flapdeg 5 0 20 .7 30 1
curve lock flapdeg 0 0 5 1                  # the outer ailerons only work with the flaps out
move body
move plug
both
move fa% T 0 -.20 1.35 fowler T 0 -.18 0 flap H fa% flap .82
move fb% T 0 -.30 1.75 fowler T 0 -.38 -.10 flap H fa% flap .82 H fb% flap .75
move fc% T 0 -.16 .95 fowler T 0 -.12 0 flap H fc% flap 1.05
move ai% H ai% ail% 16d H ai% flap .30
move ao% H ao% ail% 20d
move ka% H ka% lead 118d
move kb% H kb% lead 118d
move kc% H kc% lead 118d
move sp% H sp% brake -24d H sp% ground -45d H sp% rsp% -24d
move el% H el% ele
move enga%
move engb%
move reva% T 0 0 .62 rev
move revb% T 0 0 .62 rev
move fana% T @EA one R 0 0 0 0 0 1 fan%
move fanb% T @EB one R 0 0 0 0 0 1 fan%
move dm% R .10 -3.047 0 0 0 1 doors -84d
move holeM% ? doors .01
move db% R 2.9 -2.437 0 0 0 1 doors 80d
move holeB% ? doors .01
move dF% @NF doors 84d
move holeF% ? doors .01
move dA% @NA stay 84d
move holeA% ? stay .01
move gw% ! swing .999 T 0 1 0 comp% R 5.5 -1.5 .095 0 0 1 swing -86d
move gww% ! swing .999 T 0 1 0 comp% R 5.5 -1.5 .095 0 0 1 swing -86d
move gb% ! swing .999 T 0 1 0 bodycomp% R 1.92 -1.6 3.085 1 0 0 swing 98d
move gbw% ! swing .999 T 0 1 0 bodycomp% R 1.92 -1.6 3.085 1 0 0 swing 98d
end
move ng ! swing .999 T 0 1 0 comp0 R 0 -1.55 -27.61 1 0 0 swing 101d R 0 0 -27.91 0 1 0 steer -1
move nw ! swing .999 T 0 1 0 comp0 R 0 -1.55 -27.61 1 0 0 swing 101d R 0 0 -27.91 0 1 0 steer -1 R 0 -4.67 -27.96 1 0 0 wheel0 -1
move ra H ra rud
move rb H rb rud
'''
import sys
def keel(x,z): # underside of the hull, like skinY in core/models.cpp
    d=z+35.7
    for a,b in zip(H,H[1:]):
        if d<=b[0]: break
    t=(d-a[0])/(b[0]-a[0]); hw,bot,m=(lerp(a[i],b[i],t) for i in(1,3,4)); return m-(m-bot)*math.sqrt(1-(x/hw)**2)
def edge(x,z0,z1): y0,y1=keel(x,z0),keel(x,z1); q=math.hypot(y1-y0,z1-z0); return f'R {x} {y0:.3f} {z0} 0 {(y1-y0)/q:.4f} {(z1-z0)/q:.4f}' # hinge along the sloping hull
move=move.replace('@NF',edge(.72,-31,-27.6)).replace('@NA',edge(.6,-27.55,-26.3))
for n,e in zip('AB',E): move=move.replace('@E'+n,f'{e[0]} {e[1]} {e[2]-8.05:.2f}')
ck=open(sys.argv[2]).read() if len(sys.argv)>2 else '\n[cockpit]\neye -.55 3.93 -30.16\nmove cabin\n'
open(sys.argv[1],'w').write(head+'\n[shape]\n'+'\n'.join(o)+'\n'+move+ck)
