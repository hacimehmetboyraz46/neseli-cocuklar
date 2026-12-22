import base64,json,os,subprocess,sys,urllib.request
for p in sys.argv[1:]:
    m=p[:-4]+".mp3"; subprocess.run(["ffmpeg","-v","error","-y","-i",p,"-b:a","128k",m],check=True)
    t="Bu Türkçe bir çocuk şarkısı. 1) Duyduğun sözleri, düzeltmeden, AYNEN duyduğun gibi satır satır yaz; anlaşılmayan yere [?] koy. 2) 10 üzerinden puanla: Türkçe telaffuz, anlaşılırlık, ezgi, ses kalitesi (cızırtı/bozulma). 3) Şarkıyı kim söylüyor (kadın/erkek/çocuk/koro), yabancı aksan var mı, tek cümle."
    b=json.dumps({"contents":[{"parts":[{"text":t},{"inlineData":{"mimeType":"audio/mp3","data":base64.b64encode(open(m,"rb").read()).decode()}}]}]}).encode()
    for mod in ("gemini-3.7-flash","gemini-3.5-flash-lite"):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{mod}:generateContent",b,{"Content-Type":"application/json","x-goog-api-key":"dummy"}),timeout=90)); print("==",p,mod,"\n"+r["candidates"][0]["content"]["parts"][0]["text"],flush=True); break
        except Exception as e: print(mod,e)
