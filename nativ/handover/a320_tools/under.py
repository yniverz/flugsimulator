from pose import *
L=[(3.82,-.67,.95),(-3.82,-.67,.95),(5.75,-1.72,-5.40),(-5.75,-1.72,-5.40),(4.26,-3.08,1),(3.34,-3.08,1),(-3.34,-3.08,1),(-4.26,-3.08,1)]
U=[(588,688),(1338,674),(385,168),(1556,163),(543,862),(639,862),(1316,847),(1408,846)]
# image right = -x, image up = forward; camera below looking up, up vector = -z
C=Pose((1920,1280),(0,-60,3),(0,0,0),3500,L,U,up=(0,0,-1),w=[1,1,.25,.25,1,1,1,1],fprior=.8); 
if __name__=='__main__':
  print(C)
  B=dict(pivot_out=(568,700),front_mid=(600,680),stay_top=(700,657),front_in=(712,665),light=(747,675),s1=(730,695),s2=(750,712),in_front=(772,715),in_rear=(772,751),rear_mid=(690,752),rear_out=(610,755),flapTEroot=(766,911),flapgap=(772,817),kinkTE=(340,896),wingTE_root=(772,778),LEroot=(735,325),fair_mid=(766,440),doorF=(850,670),doorFo=(790,688),doorR=(850,840),doorRo=(790,815),doorIn=(946,700),ram=(822,569),ram2=(1024,568),beacon=(971,497),ft_f=(482,620),ft_r=(480,955),ft2_f=(153,658),ft2_r=(150,997),kinkcowl=(388,524),core_end=(387,665),core_w0=(358,660),core_w1=(422,655))
  for n,(u,v) in B.items(): print(n,[C.at(u,v,1,y).round(2)[[0,2]].tolist() for y in (-1.9,-1.7,-1.2,-1.0,-.8)])
