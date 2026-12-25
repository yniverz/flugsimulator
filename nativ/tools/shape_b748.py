# First version of the shape, physics and paint of flugzeuge/b748.flugzeug. Usage: python3 shape_b748.py <out.flugzeug> <cockpit.txt from cockpit_b748.js>. Overwrites the file: edit the .flugzeug by hand OR here.
import math
o=[];P=o.append
def R(*a): P('  '+' '.join(('%.4f'%v).rstrip('0').rstrip('.') if isinstance(v,float) else str(v) for v in a))
D=lambda d:round(d-35.7,3)
lerp=lambda a,b,t:a+(b-a)*t
W=[(0,-2.15,-13.7,16.5,.136,.012,3.2),(3.25,-1.75,-10.87,13.9,.134,.014,2.8),(12.9,-.50,-2.48,8.5,.105,.018,1.2),(22,.75,5.44,6.2,.092,.02,.2),(31.5,2.25,13.7,4.1,.085,.02,-1.2),(33.2,2.56,15.9,2.7,.08,.018,-1.4),(34.2,2.78,17.75,1.15,.07,.015,-1.5)]
def wing(x):
    for a,b in zip(W,W[1:]):
        if x<=b[0]: break
    t=(x-a[0])/(b[0]-a[0]); return [lerp(p,q,t) for p,q in zip(a,b)]
P('part body');P('# z, half width, top, bottom, height of the widest point, roundness, upper lobe: half width, middle, top of the lower lobe')
P('hull H 30 seg=72 crease=.3 curve=cubic step=.3,1.1,-26,8')
H=[(0,.04,-.42,-.56,-.49,0,0,0),(.08,.27,-.20,-.78,-.49,0,0,0),(.3,.60,.13,-1.06,-.46,0,0,0),(.6,.92,.52,-1.33,-.42,.20,.4,.42),(1.0,1.27,1.0,-1.60,-.36,.50,.65,.80),(1.5,1.62,1.58,-1.86,-.28,.82,.95,1.22),(2.0,1.91,2.18,-2.08,-.20,1.10,1.22,1.60),(2.6,2.20,2.92,-2.29,-.11,1.40,1.55,2.0),(3.2,2.44,3.56,-2.46,-.03,1.64,1.86,2.35),(3.9,2.66,4.03,-2.61,.05,1.84,2.10,2.68),(4.8,2.88,4.42,-2.82,.15,2.06,2.32,3.05),(6.2,3.06,4.62,-2.90,.22,2.20,2.40,3.28),(8.0,3.19,4.75,-2.94,.28,2.31,2.44,3.45),(10,3.25,4.80,-2.95,.30,2.35,2.45,3.55),(27.5,3.25,4.80,-2.95,.30,2.35,2.45,3.55),(30,3.25,4.70,-2.95,.30,2.30,2.40,3.55),(32.5,3.25,4.46,-2.95,.30,2.18,2.28,3.55),(35,3.25,4.13,-2.95,.30,2.0,2.12,3.55),(37.5,3.25,3.82,-2.95,.30,1.78,1.98,3.55),(40,3.25,3.60,-2.95,.30,1.5,1.9,3.55),(43,3.25,3.55,-2.95,.30,0,1.8,3.55),(46,3.25,3.55,-2.86,.32,0,0,0),(49,3.24,3.55,-2.58,.38,0,0,0),(52,3.18,3.55,-2.16,.50,0,0,0),(56,3.00,3.54,-1.50,.74,0,0,0),(60,2.68,3.52,-.80,1.08,0,0,0),(64,2.22,3.48,.02,1.50,0,0,0),(68,1.62,3.42,.88,1.98,0,0,0),(71,1.08,3.33,1.56,2.36,0,0,0),(73.2,.62,3.20,2.08,2.62,0,0,0),(74.2,.34,3.06,2.34,2.70,0,0,0)]
for d,hw,t,b,m,uh,uc,lt in H: R(D(d),hw,t,b,m,0,uh,uc,lt)
P('tube 3 seg=14');R(0,2.70,38.4,.24);R(0,2.71,38.62,.23)
P('# belly fairing: name, material, z from, to, height, half width, half height');P('bulge B 31 -14.5 11.5 -1.95 3.52 1.42 round=.36 box=.62 n=26 seg=40 crease=.2')
P('# distance from the centre, height, leading edge, chord, thickness, camber, twist');P('wing W')
for r in W: R(*r)
P('wing T');R(0,1.75,25.7,9.3,.11,0,0);R(11.1,3.11,35.7,2.6,.095,0,0)
P('fin F');R(3.0,0,23.86,10.8,.105,0,0);R(14.4,0,36.75,3.8,.095,0,0)
P('both')
for a,b,n,c1 in((2.2,3.4,2,.76),(3.4,10.9,7,.71),(10.9,13.3,3,.74),(13.3,22.9,8,.71),(22.9,25,2,.74),(25,31.4,6,.73)): P(f'skin W {a} {b} {n} .035 {c1} 31')
P('skin W 22.9 25 2 .735 1 31');P('skin W 31.4 34.2 8 0 1 31')
P('skin W 2.2 31.4 26 0 .045 34 # bright leading edge')
def pylon(x,ex,ey,ez):
    P(f'loft 31 at={x},0,0 caps=3 crease=.7 # pylon'); w=wing(x); z0,z1=ez-8.1,w[2]+w[3]*.62
    for i in range(13):
        k=i/12; z=lerp(z0,z1,k); c=(z-w[2])/w[3]; und=w[1]-.045*w[3]*min(1,max(c*6,0)) if c>0 else None
        top=lerp(ey+1.62,w[1]+.10,min(1,max((z-z0)/(w[2]+.6-z0),0))**1.25) if c<.06 else w[1]-.03*w[3]
        bot=ey+lerp(1.30,1.05,k) if z<ez-4.9 else lerp(ey+1.15,w[1]-.10*w[3]*.6-.25,min(1,(z-(ez-4.9))/(z1-(ez-4.9))))
        bot=min(bot,top-.06); hw=.30*math.sin(math.pi*min(max(k*.93+.05,0),1))**.7+.02
        R(-hw*.8,bot,z,hw*.8,bot,z,hw,(top+bot)/2,z,hw*.85,top,z,0,top+.05,z,-hw*.85,top,z,-hw,(top+bot)/2,z)
pylon(11.7,11.7,-2.38,0);pylon(20.8,20.8,-1.53,7.7)
for x,L,r in((4.7,6.2,.36),(8.7,5.6,.34),(15.6,4.7,.29),(20.2,4.3,.26)):
    w=wing(x); z0=w[2]+w[3]*.56; P(f'rings 31 at={x},{w[1]-.045*w[3]-.1:.3f},0 seg=14 # flap track')
    for i in range(13):
        k=i/12; q=r*math.sin(math.pi*min(max(k,.01),.99))**.62; R(z0+k*L,0,-.10*k,q*.62,q)
P('tube 12/13');R(33.75,2.70,16.95,.08);R(33.95,2.74,17.3,.08)
P('tube 4 seg=5 # static dischargers')
R(28,1.70,14.9,.012);R(28,1.68,15.25,.006)
P('skin T .2 11.1 10 0 .72 31');P('end')
P('skin F 3.0 14.4 12 0 .68 35');P('foils 30 0 1 upright=1 # fillet in front of the fin');R(0,3.05,17.5,8,.035);R(0,3.75,22.4,3.4,.045);R(0,4.6,25.2,1.4,.05)
for z,y in((-21.5,4.78),(-13,4.78),(6.5,3.52)): P('foils 1 0 1 upright=1 # antenna');R(0,y,z,.55,.12);R(0,y+.42,z+.3,.26,.1)
P('rings 1 seg=20 crease=.3 # satellite dome')
for i in range(11):
    k=i/10; q=math.sin(math.pi*min(max(k,.01),.99))**.5; R(9.5+k*3.6,0,3.48,.75*q,.30*q)
P('tube 12');R(0,4.76,-9.5,.13);R(0,4.93,-9.5,.13);P('tube 12');R(0,-3.32,2.5,.13);R(0,-3.46,2.5,.13)
P('both')
P('part fa% # inner flap: two slotted segments');P('skin W 3.45 10.85 7 .70 .915 31 nose=.05');P('hinge fa% W 3.45 10.85 .71')
P('part fb%');P('skin W 3.45 10.85 7 .885 1 31 nose=.03');P('hinge fb% W 3.45 10.85 .90')
P('part fc% # outer flap');P('skin W 13.35 22.85 8 .70 1 31 nose=.05');P('hinge fc% W 13.35 22.85 .71')
P('part ai% # inner aileron');P('skin W 10.95 13.25 3 .74 1 31 nose=.05');P('hinge ai% W 10.95 13.25 .745')
P('part ao% # outer aileron');P('skin W 25.05 31.35 6 .73 1 31 nose=.05');P('hinge ao% W 25.05 31.35 .735')
P('part ka% # Krueger flaps: folded below the leading edge');P('spoilers W .03 .125 34 under=1');[R(a,b) for a,b in((4.1,6.6),(6.65,9.1),(9.15,10.7))];P('hinge ka% W 4.1 10.7 .03')
P('part kb%');P('spoilers W .03 .15 34 under=1');[R(a,b) for a,b in((12.8,15.3),(15.35,17.6),(17.65,19.8))];P('hinge kb% W 12.8 19.8 .03')
P('part kc%');P('spoilers W .03 .16 34 under=1');[R(a,b) for a,b in((21.9,24.3),(24.35,26.7),(26.75,29.0),(29.05,31.2))];P('hinge kc% W 21.9 31.2 .03')
P('part sp%');P('spoilers W .59 .70 36');[R(a,b) for a,b in((4.2,6.4),(6.45,8.6),(8.65,10.8),(13.5,15.8),(15.85,18.1),(18.15,20.4),(20.45,22.6))];P('hinge sp% W 4.2 22.6 .59 top=13')
P('part el%');P('skin T .9 11.0 9 .73 1 31 nose=.06');P('hinge el% T .9 11.0 .735')
def engine(n,x,y,z):
    A=f'at={x},{y},{z}'
    P(f'part eng{n}%')
    def L(m,rows,extra=''):
        P(f'lathe {m} {A} seg=54{extra}');[R(a,b) for a,b in rows]
    L(4,[(-9.42,1.345),(-9.54,1.38),(-9.60,1.44),(-9.57,1.52),(-9.42,1.60),(-9.2,1.655)]);L(33,[(-9.2,1.655),(-8.7,1.72),(-8.0,1.765),(-7.2,1.765),(-6.55,1.735)]);L(37,[(-9.42,1.345),(-9.0,1.32),(-8.3,1.325),(-7.9,1.34)]);L(3,[(-7.82,1.34),(-7.72,.45)])
    L(4,[(-5.6,1.03),(-5.0,1.02),(-4.3,.90),(-3.62,.74)],' chevron=.13,18');L(3,[(-3.75,.72),(-4.3,.70)]);L(4,[(-4.2,.50),(-3.6,.43),(-3.0,.24),(-2.6,.06),(-2.55,.005)]);L(3,[(-5.35,1.42),(-5.8,1.03)])
    P(f'part rev{n}%');L(33,[(-6.54,1.735),(-6.0,1.66),(-5.5,1.545),(-5.05,1.43)],' chevron=.20,18');L(3,[(-5.28,1.44),(-5.3,1.40),(-6.4,1.45)])
engine('a',11.7,-2.38,0);engine('b',20.8,-1.53,7.7)
for n in 'ab':
    P(f'part fan{n}%');
    if n=='a': P('# wide, curved blades of the GEnx: radius, angle and z of the leading edge, angle and z of the trailing edge')
    P('fan 38 18')
    for r,a,z,b,zz in((.42,0,-.20,.34,.16),(.62,.05,-.20,.36,.14),(.82,.11,-.19,.39,.12),(1.0,.15,-.17,.42,.10),(1.16,.17,-.13,.44,.09),(1.32,.15,-.06,.45,.09)): R(r,a,z,b,zz)
    P('lathe 39 seg=28 crease=.45');[R(a,b) for a,b in((-.74,.004),(-.66,.12),(-.5,.24),(-.3,.35),(-.1,.43))];P('uvxy')
# gears: wing gear (inwards), body gear (forwards)
def bogie(part,x,z):
    P(f'part {part}w%');
    for dz in(-.735,.735):
        for dx in(-.56,.56): P(f'wheel {dx} -4.64 {z+dz:.3f} .66 .50 at={x},0,0')
P('part gw%');P('tube 1 seg=14');R(5.5,-1.5,.35,.20);R(5.5,-3.9,.42,.19);P('tube 4 seg=14');R(5.5,-3.5,.41,.13);R(5.5,-4.64,.42,.13);P('tube 1 seg=10');R(5.5,-2.7,.40,.09);R(3.2,-1.9,.40,.08);P('tube 1');R(5.5,-2.4,.45,.07);R(5.3,-1.6,2.1,.07)
P('tube 4 seg=10 at=5.5,0,0');R(0,-4.60,-.36,.13);R(0,-4.60,1.2,.13)
for dz in(-.315,1.155): P('tube 4 at=5.5,0,0');R(-.6,-4.64,dz,.085);R(.6,-4.64,dz,.085)
P('tube 4 seg=6');R(5.5,-3.3,.72,.04);R(5.5,-3.85,.98,.04);R(5.5,-4.2,.60,.04)
P('box 31 6.02 -2.75 .35 .04 2.0 1.5');[ (P('tube 4 seg=6'),R(5.5,y,.38,.03),R(6.0,y,.36,.03)) for y in(-2.2,-3.3)]
bogie('gw',5.5,.42)
P('part gb%');P('tube 1 seg=14');R(1.92,-1.6,3.3,.20);R(1.92,-3.9,3.45,.19);P('tube 4 seg=14');R(1.92,-3.5,3.42,.13);R(1.92,-4.64,3.45,.13);P('tube 1 seg=10');R(1.92,-2.9,3.38,.08);R(1.92,-1.9,1.6,.08);P('tube 4 seg=10 at=1.92,0,0');R(0,-4.60,2.67,.13);R(0,-4.60,4.23,.13)
for dz in(2.715,4.185): P('tube 4 at=1.92,0,0');R(-.6,-4.64,dz,.085);R(.6,-4.64,dz,.085)
P('tube 4 seg=6');R(1.92,-3.3,3.72,.04);R(1.92,-3.85,3.98,.04);R(1.92,-4.2,3.62,.04)
bogie('gb',1.92,3.45)
P('# doors follow the hull, dark bays sit just below it: x from, to, z from, to, distance, material, thickness')
for a in('part dm%|door B .10 1.75 -1.6 1.9 .025 31 .06','part holeM%|door B .12 1.72 -1.55 1.85 .013 3 0','part db%|door B .95 2.9 2.0 5.2 .025 31 .06','part holeB%|door B .97 2.87 2.05 5.15 .013 3 0','part dF%|door H .015 .72 -31.0 -27.6 .02 31 .04','part holeF%|door H 0 .70 -30.95 -27.6 .010 3 0','part dA%|door H .015 .60 -27.55 -26.3 .02 31 .04','part holeA%|door H 0 .58 -27.55 -26.35 .010 3 0'): o.extend(a.split('|'))
P('end')
P('part plug # dark filling inside the slots of the rudders');P('skin F 3.7 14.2 9 .62 .76 3 thin=.74');P('both');P('skin T 1.0 10.9 8 .66 .79 3 thin=.74');P('skin W 25.1 31.3 5 .67 .78 3 thin=.78');P('skin W 11.0 13.2 2 .68 .79 3 thin=.78');P('end')
P('part ra # rudder, lower and upper half');P('skin F 3.6 8.7 6 .69 1 35 nose=.06');P('hinge ra F 3.6 8.7 .695');P('part rb');P('skin F 8.75 14.35 6 .69 1 35 nose=.06');P('hinge rb F 8.75 14.35 .695')
P('part ng');P('tube 1 seg=14');R(0,-2.0,-27.6,.16);R(0,-4.05,-27.9,.15);P('tube 4 seg=12');R(0,-3.6,-27.83,.10);R(0,-4.67,-27.9,.10);P('tube 1');R(0,-3.4,-27.8,.07);R(0,-2.4,-26.1,.07);P('box 14 0 -3.05 -28.08 .5 .2 .1');P('tube 4');R(-.5,-4.67,-27.9,.075);R(.5,-4.67,-27.9,.075);P('tube 4 seg=6');R(0,-3.5,-27.62,.03);R(0,-4.0,-27.45,.03);R(0,-4.4,-27.75,.03)
P('part nw');P('wheel -.42 -4.67 -27.9 .63 .46');P('wheel .42 -4.67 -27.9 .63 .46')
head='''# Boeing 747-8 Intercontinental - Flugzeugdatei für den Flugsimulator Nordhaven. Aufbau der Datei: FORMAT.md
# Length, span, height, wing area, sweep, hull width, wheelbase, engine data, weights, VMO/MMO and approach speed are published figures.
# Estimated: door positions, places of the single gear legs, inner engines, aerodynamic coefficients. Flap limits come from flash cards only.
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
wheel 0 -5.30 -27.9 5.2e5 1.1e5 steer       # x, y, z, spring, damper
wheel -5.5 -5.30 .42 1.75e6 4.2e5 brake
wheel 5.5 -5.30 .42 1.75e6 4.2e5 brake
wheel -1.92 -5.30 3.45 1.75e6 4.2e5 brake
wheel 1.92 -5.30 3.45 1.75e6 4.2e5 brake
touch "Bug" 0 -.5 -35.3                     # points that may touch the ground
touch "Heck" 0 -.45 26.3
touch "linke Tragfläche" -33.8 2.3 17
touch "rechte Tragfläche" 33.8 2.3 17
touch "linkes Triebwerk" -11.7 -4.12 -7
touch "rechtes Triebwerk" 11.7 -4.12 -7
touch "linkes Triebwerk" -20.8 -3.27 .7
touch "rechtes Triebwerk" 20.8 -3.27 .7
touch "Rumpf" 0 -3.0 -20
touch "Rumpf" 0 -3.35 4
touch "Kabine" 0 4.8 -15
touch "Leitwerk" 0 14.2 38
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
landing 0 -3.2 -28
wingtip 33.9 2.74 17.2
tail 0 2.75 38.7
beacon 0 4.98 -9.5
beacon 0 -3.55 2.5
power 4.2

[effects]
exhaust -11.7 -2.38 -3.6
exhaust 11.7 -2.38 -3.6
exhaust -20.8 -1.53 4.1
exhaust 20.8 -1.53 4.1
nozzle .85
contrail -11.7 -2.38 -3.6
contrail 11.7 -2.38 -3.6
contrail -20.8 -1.53 4.1
contrail 20.8 -1.53 4.1
contrailwidth 1.55
flapvortex -22.9 .6 11.8
flapvortex 22.9 .6 11.8
tipvortex -34.1 2.77 18.6
tipvortex 34.1 2.77 18.6
vortexspan 53.6

[sound]                 # sound of the fan: blade frequency at full power, rotation; four big slow fans hum lower than the A320's
fan 1050
buzz 44
volume 1.35
low .75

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
windows .508 1.02 .137 .194         # distance, height, half width, half height
windowrow -28.4 24.6 .10            # from, to, corner radius
upperwindows 3.42 -27.9 -6.6 1      # upper deck: height, from, to, 1 = on
doors .53 .96 .95 1.32              # half width, half height, height of the middle, height of the small window
doorz -25.9 -13.6 -1.4 11.4
doorz2 25.6 10000 -15.4 3.42        # fifth door, spare, door of the upper deck: z and height
tailband -1.35 .3 23.4 1.1          # grey below this height; coloured tail: height, z, slope of its edge
stripe -1.55 -.65                   # stripe in the second colour in front of it
titlebox -24.2 -11.2 1.62 2.98      # lettering: z from, to, height from, to
regbox 14.2 18.2 1.72 2.62
cockpit -30.9 -31.2 2.93 3.70       # windscreen: only in front of z, middle, lower and upper edge
panes1 .035 .60 .64 1.05            # panes as angles from the nose
panes2 1.10 1.50 .05 .10
nose -29.6 -34.3                    # hull hidden in front of z when sitting inside, edge of the radome
seams -19.7 -9.5 7.2 17.8
nacelle -6.545 -8.75 .07            # seam and coloured stripe, measured like engine1
emblem 20.5 -4.5 16.0 17.0          # rings on the fin: middle z, height, radii
emblem2 17.5 17.9 99 36.6           # white ring, coloured tip of the sharklet above this height, soot of the APU from z
soot 5 7 12 24
engine1 11.7 -2.38 0 16.2           # x, y, z of the inner engine, beyond this distance the outer one counts
engine2 20.8 -1.53 7.7 1
hull1 -35.6 -.45 .20                # simplified bodies for the reflections: hull as cones (z, height, radius)
hull2 -33.7 -.16 2.10
hull3 -27 .30 3.22
hull4 10 .30 3.24
hull5 26 1.3 2.40
hull6 38.4 2.70 .36
hump1 -33.2 2.0 1.45
hump2 -27 2.45 2.33
hump3 -6 2.40 2.30
belly1 -3.4 -3.35 -12.5
belly2 3.4 -1.2 9.5
wing1 .1295 -2.15 .42               # slope, height at the centre, half thickness
wing2 3.2 12.9 33.8                 # x from, kink, to
wing3 -13.7 .870 16.5 8.5           # leading edge at the centre, sweep, chord at the centre and at the kink
wing4 3.4 34                        # chord at x
tail1 .1228 1.75 .25
tail2 .8 0 11.1
tail3 26.4 35.7 8.8 2.6
fin1 3.0 11.4 23.86 36.75
fin2 10.8 3.8
cowlz -9.60 -8.0 -6.55 -5.05
cowlr 1.56 1.765 1.735 1.43
core -5.1 1.02 -3.62 .74
pylon -7.9 2.2 1.35 1.95
engfar 130
panelcolour .205 .182 .150 1        # brown-grey Boeing panels, dark frames
plasticcolour .125 .112 .095 1

[crash]                 # part, hangs on, centre, half size, mass, speed in m/s at which it breaks off
radius 3.2
shatter 26
part mid - 0 .4 -2 3.2 3.4 13 78000 11
part nose mid 0 .8 -24.5 3 3.4 9.5 34000 10.5 wear=900
part aft mid 0 1.2 18.5 3 2.4 7.5 30000 8.5 wear=900
part tail aft 0 7.5 32 .7 6 6 13000 9
part hsL tail -6 2.5 31.5 5 .5 3 3500 5
part hsR tail 6 2.5 31.5 5 .5 3 3500 5
part wL mid -8 -1.2 -.5 4.6 .7 5.5 20000 10.5 fuel=.34 wear=1500
part wR mid 8 -1.2 -.5 4.6 .7 5.5 20000 10.5 fuel=.34 wear=1500
part oL wL -23.5 1 8.5 9.8 .5 3.5 7500 5.5 fuel=.16 wear=160
part oR wR 23.5 1 8.5 9.8 .5 3.5 7500 5.5 fuel=.16 wear=160
part eL wL -11.7 -2.38 -6.6 1.7 1.7 3 6800 5 wear=130 engine
part eR wR 11.7 -2.38 -6.6 1.7 1.7 3 6800 5 wear=170 engine
part fL oL -20.8 -1.53 1.1 1.7 1.7 3 6800 5 wear=130 engine
part fR oR 20.8 -1.53 1.1 1.7 1.7 3 6800 5 wear=150 engine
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
take hs% * x=1.9,99 y=1.4,99 z=25.5,99
take w% * x=3.4,14 z=-99,20 jag=.5
take o% * x=3.4,99 z=-99,22
take tail * z=27,99 jag=.5
take tail * y=3.75,99 z=16,99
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
move fana% T 11.7 -2.38 -8.05 one R 0 0 0 0 0 1 fan%
move fanb% T 20.8 -1.53 -.35 one R 0 0 0 0 0 1 fan%
move dm% R .10 -3.3 0 0 0 1 doors -84d
move holeM% ? doors .01
move db% R 2.9 -2.95 0 0 0 1 doors 80d
move holeB% ? doors .01
move dF% R .72 -2.72 0 0 0 1 doors 84d
move holeF% ? doors .01
move dA% R .60 -2.74 0 0 0 1 stay 84d
move holeA% ? stay .01
move gw% ! swing .999 T 0 1 0 comp% R 5.5 -1.5 .35 0 0 1 swing -86d
move gww% ! swing .999 T 0 1 0 comp% R 5.5 -1.5 .35 0 0 1 swing -86d
move gb% ! swing .999 T 0 1 0 bodycomp% R 1.92 -1.6 3.3 1 0 0 swing 98d
move gbw% ! swing .999 T 0 1 0 bodycomp% R 1.92 -1.6 3.3 1 0 0 swing 98d
end
move ng ! swing .999 T 0 1 0 comp0 R 0 -2.1 -27.6 1 0 0 swing 100d R 0 0 -27.85 0 1 0 steer -1
move nw ! swing .999 T 0 1 0 comp0 R 0 -2.1 -27.6 1 0 0 swing 100d R 0 0 -27.85 0 1 0 steer -1 R 0 -4.67 -27.9 1 0 0 wheel0 -1
move ra H ra rud
move rb H rb rud
'''
import sys
ck=open(sys.argv[2]).read() if len(sys.argv)>2 else '\n[cockpit]\neye -.55 3.42 -31.75\nmove cabin\n'
open(sys.argv[1],'w').write(head+'\n[shape]\n'+'\n'.join(o)+'\n'+move+ck)
