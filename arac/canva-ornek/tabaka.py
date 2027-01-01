# python tabaka.py ad  -> kurulan sahnelerin tek sayfalık görünümü
import cv2,json,sys,numpy as np
a=sys.argv[1];L=[]
for p,s in json.load(open(a+'-hareket.json'))['sahneler'].items():
    im=cv2.resize(cv2.imread(p+'_arka.jpg'),(1080,1920)).astype(float)
    for i in range(len(s['karakter'])):
        q=cv2.imread(f'{p}_k{i}.png',-1).astype(float);al=q[...,3:]/255;im=im*(1-al)+q[...,:3]*al
    im=cv2.resize(im.astype(np.uint8),(324,576),interpolation=cv2.INTER_AREA);cv2.putText(im,p,(5,22),0,.7,(0,0,255),2);L.append(im)
while len(L)%5:L.append(np.zeros_like(L[0]))
cv2.imwrite(f'/root/nv-cikti/{a}/tabaka.png',np.vstack([np.hstack(L[i:i+5]) for i in range(0,len(L),5)]))
