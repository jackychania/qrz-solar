#!/usr/bin/env python3
"""Genera solar_ea7jcl.png con los datos de propagación de HamQSL (N0NBH)
con el diseño de la página QRZ de EA7JCL.
Uso:  python3 solar_ea7jcl.py /ruta/salida/solar_ea7jcl.png
      python3 solar_ea7jcl.py salida.png --demo     (datos de ejemplo, sin internet)
      python3 solar_ea7jcl.py salida.png --reserva  (imagen «sin datos» para la galería de QRZ)
Requiere: python3-pil (Pillow) y fuentes DejaVu (fonts-dejavu-core).
"""
import os, sys, urllib.request, xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

URL = "https://www.hamqsl.com/solarxml.php"
DEMO = """<solar><solardata><updated>18 Dec 2026 1300 GMT</updated><solarflux>86</solarflux>
<aindex>5</aindex><kindex>0</kindex><xray>B1.5</xray><sunspots>55</sunspots><heliumline>96.6</heliumline>
<protonflux>14</protonflux><electonflux>2740</electonflux><aurora>1</aurora><normalization>1.99</normalization>
<latdegree>67.5</latdegree><solarwind>341.3</solarwind><magneticfield>-0.2</magneticfield>
<calculatedconditions><band name="80m-40m" time="day">Good</band><band name="30m-20m" time="day">Fair</band>
<band name="17m-15m" time="day">Poor</band><band name="12m-10m" time="day">Poor</band>
<band name="80m-40m" time="night">Good</band><band name="30m-20m" time="night">Fair</band>
<band name="17m-15m" time="night">Poor</band><band name="12m-10m" time="night">Poor</band></calculatedconditions>
<calculatedvhfconditions><phenomenon name="vhf-aurora" location="northern_hemi">Band Closed</phenomenon>
<phenomenon name="E-Skip" location="europe">Band Closed</phenomenon><phenomenon name="E-Skip" location="north_america">Band Closed</phenomenon>
<phenomenon name="E-Skip" location="europe_6m">Band Closed</phenomenon><phenomenon name="E-Skip" location="europe_4m">Band Closed</phenomenon>
</calculatedvhfconditions><geomagfield>INACTIVE</geomagfield><signalnoise>S0-S1</signalnoise><muf>NoRpt</muf>
</solardata></solar>"""

def fnt(size, bold=False):
    for p in (["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"] if bold else []) + \
             ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]:
        try: return ImageFont.truetype(p, size)
        except OSError: pass
    return ImageFont.load_default()

def get(sd, tag, default="-"):
    e = sd.find(tag); return (e.text or default).strip() if e is not None and e.text else default

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "solar_ea7jcl.png"
    reserva = "--reserva" in sys.argv
    if "--demo" in sys.argv or reserva: raw = DEMO
    else:
        req = urllib.request.Request(URL, headers={"User-Agent": "solar-widget/1.0"})
        raw = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    sd = ET.fromstring(raw).find("solardata")

    AMB=(255,179,0); TXT=(242,232,213); DIM=(201,180,140); BG=(28,23,17); CARD=(50,41,27); LINE=(104,84,46)
    COL={"Good":(46,204,113),"Fair":(255,179,0),"Poor":(231,76,60)}
    W,H=640,330
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    # cabecera
    for y in range(26):
        k=y/26; d.line([(0,y),(W,y)],fill=(int(61-30*k),int(42-21*k),int(9-5*k)))
    d.text((12,5),"☀ PROPAGACIÓN / PROPAGATION",font=fnt(13,True),fill=(255,227,163))
    upd="" if reserva else get(sd,"updated"); d.text((W-12-d.textlength(upd,font=fnt(12)),6),upd,font=fnt(12),fill=(46,204,113))

    def tile(x,y,w,h,label,val,unit="",color=AMB,bar=None):
        d.rounded_rectangle([x,y,x+w,y+h],radius=8,fill=CARD,outline=LINE)
        d.text((x+10,y+6),label,font=fnt(11),fill=DIM)
        d.text((x+10,y+20),val,font=fnt(22,True),fill=color)
        if unit: d.text((x+12+d.textlength(val,font=fnt(22,True)),y+29),unit,font=fnt(10),fill=DIM)
        if bar is not None:
            frac,cols=bar; bx,by,bw=x+10,y+h-12,w-20
            d.rounded_rectangle([bx,by,bx+bw,by+5],radius=2,fill=(20,16,10))
            d.rounded_rectangle([bx,by,bx+max(4,int(bw*frac)),by+5],radius=2,fill=cols)
    def kcol(k):
        try: k=float(k)
        except ValueError: return AMB
        return (46,204,113) if k<4 else AMB if k<5 else (231,76,60)
    def f(v):
        try: return float(v)
        except ValueError: return 0.0
    sfi,ssn,a,k=get(sd,"solarflux"),get(sd,"sunspots"),get(sd,"aindex"),get(sd,"kindex")
    y0=36; tw=148; gap=8
    tile(12,y0,tw,60,"SFI · flujo solar",sfi,"",AMB,(min(1,(f(sfi)-60)/240),AMB))
    tile(12+(tw+gap),y0,tw,60,"SSN · manchas",ssn,"",AMB,(min(1,f(ssn)/250),AMB))
    tile(12+2*(tw+gap),y0,tw,60,"A-index",a,"",kcol(f(a)/8),(min(1,f(a)/50),kcol(f(a)/8)))
    tile(12+3*(tw+gap),y0,tw,60,"K-index",k,"/ 9",kcol(k),(min(1,f(k)/9),kcol(k)))
    y1=y0+68
    tile(12,y1,tw,52,"Rayos X",get(sd,"xray"))
    tile(12+(tw+gap),y1,tw,52,"Viento solar",get(sd,"solarwind"),"km/s")
    bz=get(sd,"magneticfield"); tile(12+2*(tw+gap),y1,tw,52,"Bz",bz,"nT",(231,76,60) if f(bz)<-5 else AMB)
    tile(12+3*(tw+gap),y1,tw,52,"Lat. aurora",get(sd,"latdegree")+"°")

    # condiciones HF
    y2=y1+62
    d.rounded_rectangle([12,y2,12+2*tw+gap,H-30],radius=8,fill=CARD,outline=LINE)
    d.text((22,y2+6),"HF",font=fnt(12,True),fill=AMB)
    d.text((132,y2+6),"DÍA",font=fnt(11),fill=DIM); d.text((222,y2+6),"NOCHE",font=fnt(11),fill=DIM)
    conds={(b.get("name"),b.get("time")):(b.text or "").strip() for b in sd.iter("band")}
    for i,band in enumerate(["80m-40m","30m-20m","17m-15m","12m-10m"]):
        yy=y2+26+i*22
        d.text((22,yy),band,font=fnt(13,True),fill=TXT)
        for j,t in enumerate(["day","night"]):
            c=conds.get((band,t),"-"); col=COL.get(c,DIM); x=124+j*92
            d.rounded_rectangle([x,yy-1,x+80,yy+16],radius=8,fill=tuple(int(v*0.25) for v in col),outline=col)
            d.text((x+40-d.textlength(c,font=fnt(12,True))/2,yy+1),c,font=fnt(12,True),fill=col)
    # VHF + varios
    x3=12+2*tw+2*gap
    d.rounded_rectangle([x3,y2,W-12,H-30],radius=8,fill=CARD,outline=LINE)
    d.text((x3+10,y2+6),"VHF",font=fnt(12,True),fill=AMB)
    vhf={(p.get("name"),p.get("location")):(p.text or "").strip() for p in sd.iter("phenomenon")}
    rows=[("Aurora",("vhf-aurora","northern_hemi")),("6m EsEU",("E-Skip","europe_6m")),("4m EsEU",("E-Skip","europe_4m")),("2m EsEU",("E-Skip","europe"))]
    for i,(lbl,key) in enumerate(rows):
        yy=y2+26+i*17; v=vhf.get(key,"-"); op="Closed" not in v and v!="-"
        d.ellipse([x3+12,yy+4,x3+20,yy+12],fill=(46,204,113) if op else (231,76,60))
        d.text((x3+28,yy),lbl,font=fnt(12),fill=TXT)
        d.text((x3+108,yy),"Abierta" if op else "Cerrada",font=fnt(12,True),fill=(46,204,113) if op else (231,76,60))
    yy=y2+26+4*17+4
    d.line([(x3+10,yy),(W-22,yy)],fill=LINE)
    for i,(lbl,val) in enumerate([("Geomag",get(sd,"geomagfield")),("Ruido",get(sd,"signalnoise"))]):
        d.text((x3+12+i*138,yy+5),lbl,font=fnt(11),fill=DIM)
        d.text((x3+12+i*138+d.textlength(lbl+" ",font=fnt(11)),yy+4),val,font=fnt(12,True),fill=AMB)
    # pie (crédito obligatorio a N0NBH)
    d.text((12,H-22),"Datos: N0NBH · www.hamqsl.com",font=fnt(11),fill=DIM)
    s="EA7JCL · Granada"; d.text((W-12-d.textlength(s,font=fnt(11,True)),H-22),s,font=fnt(11,True),fill=AMB)
    if reserva:
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
        od.rectangle([0,27,W,H-28],fill=(28,23,17,248))
        im=Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB"); d=ImageDraw.Draw(im)
        for txt,y,sz,col in [("☀  PROPAGACIÓN",120,22,AMB),("Datos no disponibles ahora mismo",158,14,TXT),("Data temporarily unavailable · www.hamqsl.com",182,12,DIM)]:
            fo=fnt(sz,True); d.text(((W-d.textlength(txt,font=fo))/2,y),txt,font=fo,fill=col)
    tmp=out+".tmp.png"; im.save(tmp,optimize=True); os.replace(tmp,out)  # nunca deja una imagen a medias

if __name__ == "__main__":
    main()
