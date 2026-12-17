import numpy as np, wave, sys
SR=44100
def midi(n): return 440*2**((n-69)/12)
def pluck(f,d):
    t=np.arange(int(SR*d))/SR
    return sum(np.sin(2*np.pi*f*k*t)/k**1.6 for k in range(1,6))*np.exp(-5*t)
def bell(f,d):
    t=np.arange(int(SR*d))/SR
    return (np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*f*2.76*t))*np.exp(-3*t)
def make(kind,dur,out):
    if kind=="neseli": bpm,mel,bas,inst=100,[72,74,76,79,76,74,72,74,76,79,81,79,76,74,76,72],[48,48,53,53,55,55,48,48],pluck
    else: bpm,mel,bas,inst=66,[76,79,84,79,76,74,72,74,76,72,74,67,72,74,76,72],[48,53,55,48],bell
    nd=2*60/bpm; y=np.zeros(int(SR*(dur+3)))
    i=0
    while i*nd<dur+1:
        s=int(i*nd*SR); n=inst(midi(mel[i%len(mel)]),nd*1.5); y[s:s+len(n)]+=n[:len(y)-s]*0.6
        if kind=="neseli":
            if i%2==0: b=inst(midi(bas[(i//2)%len(bas)]),nd*2); y[s:s+len(b)]+=b[:len(y)-s]*0.5
        else:
            if i%4==0: b=inst(midi(bas[(i//4)%len(bas)]),nd*4); y[s:s+len(b)]+=b[:len(y)-s]*0.5
        i+=1
    y=y[:int(SR*dur)]; f=int(1.5*SR); y[-f:]*=np.linspace(1,0,f)
    y=y/np.abs(y).max()*0.9
    w=wave.open(out,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
make(sys.argv[1],float(sys.argv[2]),sys.argv[3])
