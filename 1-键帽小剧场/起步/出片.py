"""从任意项目目录独立试片。路径可以包含中文和空格。"""
from pathlib import Path
import argparse,sys,os,tempfile,subprocess,shutil,json
here=Path(__file__).resolve().parent
root=here.parent
p=argparse.ArgumentParser()
p.add_argument('--palette',type=Path,default=root/'风格/颜色.json')
p.add_argument('--copy',type=Path,default=here/'内容.json')
p.add_argument('--out',type=Path,default=here/'stage.mp4')
p.add_argument('--width',type=int,choices=[640,960,1280,1920],default=1280)
p.add_argument('--seconds',type=float)
a=p.parse_args()
text=json.loads(a.copy.read_text())
for k,w in {'正面':4,'背面':2,'铭文':11,'问题':8,'页码':5,'键盘':9,'上排':7,'左键':4,'右键':4,'轨道':5,'轨道注':9}.items():
 if not 0<len(text[k])<=w:raise ValueError(f'{k} 可填 1 到 {w} 个字')
os.environ['JKT_PALETTE']=str(a.palette.resolve())
os.environ['JKT_COPY']=str(a.copy.resolve())
out=a.out.resolve()
if out.exists(): raise SystemExit('已有同名视频，保留原件。用 --out 另起片名。')
out.parent.mkdir(parents=True,exist_ok=True)
sys.path[:0]=[str(root/f)for f in (['vendor'] if sys.version_info[:2]==(3,9) and sys.platform=='darwin' else [])+['engine','声音']]
os.chdir(root/'engine')
from 镜头 import scene,joins,Engine,length,np
from transfer import draw
from 音效 import make
n=min(round((a.seconds or length)*30),round(length*30))
assert n>0
e=Engine(a.width)
with tempfile.TemporaryDirectory(dir=out.parent) as td:
 wav=Path(td)/'keys.wav'
 make(wav,root/'声音/节拍.json',length)
 proc=subprocess.Popen([shutil.which('ffmpeg') or '/opt/homebrew/bin/ffmpeg','-nostdin','-loglevel','error','-f','rawvideo','-pixel_format','rgba','-video_size',f'{e.w}x{e.h}','-framerate','30','-i','-','-i',str(wav),'-t',str(n/30),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','16','-preset','veryfast','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-n',str(Path(td)/'check.mp4')],stdin=subprocess.PIPE)
 try:
  for i in range(n):proc.stdin.write(np.ascontiguousarray(draw(e,i/30,scene,joins)).tobytes())
 finally:
  proc.stdin.close()
  code=proc.wait()
 if code or e.ctx.error!='GL_NO_ERROR':raise RuntimeError('渲染或编码未完成')
 (Path(td)/'check.mp4').rename(out)
print(out,n,'frames')
