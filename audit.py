"""Generate 12 synthetic cards, perform actual local OCR and record measured results."""
import pathlib, json, subprocess, hashlib, re, unicodedata, argparse, base64, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT=pathlib.Path(__file__).parent
MODEL_SHA="db1c0a91208aff00d3cf1ed2c1d23f76419afd5f024688b4f71adc3f2ce4a505"
DIGITS=str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩","01234567890123456789")
FONTS=("NotoSansArabic-Regular.ttf","NotoNaskhArabic-Regular.ttf","NotoKufiArabic-Regular.ttf")
TEXT=["فرم آزمایشی پذیرش دانشجو","گزارش نمونه برای بررسی کیفیت","شماره پرونده ساختگی"]
def norm(s):
    return " ".join(unicodedata.normalize("NFC",s).translate(DIGITS).replace("ي","ی").replace("ك","ک").split())
def distance(a,b):
    prior=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        curr=[i]
        for j,y in enumerate(b,1): curr.append(min(curr[-1]+1,prior[j]+1,prior[j-1]+(x!=y)))
        prior=curr
    return prior[-1]
def compare(expected,text,identifier,recognized_id):
    e,t=norm(expected),norm(text)
    parsed=norm(recognized_id)
    return dict(edits=distance(e,t),characters=len(e),cer=round(distance(e,t)/max(1,len(e))*100,2),
        exactId=(parsed==identifier),recognizedId=parsed,referenceLines=len(expected.splitlines()),
        recognizedLines=len([x for x in text.splitlines() if x.strip()]), lineDeficit=max(0,len(expected.splitlines())-len([x for x in text.splitlines() if x.strip()])))
def ocr(path,model,psm):
    return subprocess.check_output(["tesseract",str(path),"stdout","--tessdata-dir",str(model),"-l","fas","--psm",str(psm)],stderr=subprocess.DEVNULL).decode("utf-8").strip()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--font-dir",default="/usr/share/fonts/truetype/noto")
    p.add_argument("--model-dir",default=str(ROOT/"models"))
    p.add_argument("--out",default=str(ROOT/"data"))
    args=p.parse_args()
    model=pathlib.Path(args.model_dir)
    digest=hashlib.sha256((model/"fas.traineddata").read_bytes()).hexdigest()
    if digest!=MODEL_SHA: raise ValueError("Persian traineddata checksum differs")
    output=pathlib.Path(args.out);output.mkdir(exist_ok=True,parents=True)
    records=[]
    for i in range(12):
        id=f"{70000+i*791:06d}"
        fa=id.translate(str.maketrans("0123456789","۰۱۲۳۴۵۶۷۸۹"))
        font_name=FONTS[i%3]; path=pathlib.Path(args.font_dir)/font_name
        size=42 if i<6 else 30
        font=ImageFont.truetype(str(path),size)
        im=Image.new("RGB",(900,360),"white")
        d=ImageDraw.Draw(im)
        for j,line in enumerate(TEXT): d.text((850,25+j*77),line,font=font,fill="#161616",anchor="ra",direction="rtl",language="fa")
        d.text((850,256),fa,font=font,fill="#161616",anchor="ra",direction="rtl",language="fa")
        condition="Clean" if i<3 else "Blur 0.9px" if i<6 else "Low resolution" if i<9 else "Low resolution + blur"
        if i>=6: im=im.resize((450,180),Image.Resampling.LANCZOS)
        if 3<=i<6 or i>=9: im=im.filter(ImageFilter.GaussianBlur(radius=.9 if i<6 else 1.15))
        imgpath=output/f"sample-{i+1:02}.png"; im.save(imgpath)
        crop=im.crop((0,int(im.height*245/360),im.width,im.height)); crop_path=output/f"id-{i+1:02}.png";crop.save(crop_path)
        actual=ocr(imgpath,model,6)
        actual_id=ocr(crop_path,model,7)
        expected="\n".join(TEXT+[fa])
        records.append(dict(name=f"Sample {i+1:02}",condition=condition,font=font_name,expected=expected,identifier=id,actual=actual,
          image="data:image/png;base64,"+base64.b64encode(imgpath.read_bytes()).decode(),**compare(expected,actual,id,actual_id)))
        print(i+1,condition,records[-1]["cer"],records[-1]["recognizedId"],records[-1]["exactId"],flush=True)
    meta=dict(engine=subprocess.check_output(["tesseract","--version"],text=True).splitlines()[0],modelSha256=digest,pillow=Image.__version__,language="fas",records=records)
    (output/"results.json").write_text(json.dumps(meta,ensure_ascii=False),encoding="utf-8")
if __name__=="__main__":main()
