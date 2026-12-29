"""Execute em Santos3D com sherpa-onnx e ffmpeg para recriar as vozes."""
import sys, os, subprocess, array
from pathlib import Path
import sherpa_onnx as so
base=Path(os.environ.get('FABER_MODEL_DIR',Path.home()/'.cache/camaradas-android/voz/vits-piper-pt_BR-faber-medium'))
vits=so.OfflineTtsVitsModelConfig(model=str(base/'pt_BR-faber-medium.onnx'),tokens=str(base/'tokens.txt'),data_dir=str(base/'espeak-ng-data'))
tts=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=vits,num_threads=2)))
dora=Path(os.environ["DORA_MODEL_DIR"])
kokoro=so.OfflineTtsKokoroModelConfig(model=str(dora/'model.int8.onnx'),voices=str(dora/'voices.bin'),tokens=str(dora/'tokens.txt'))
atendente=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=kokoro,num_threads=2)))
import ctypes as ct, re
es=ct.CDLL('libespeak-ng.so.1')
es.espeak_Initialize(2,0,None,0)
assert es.espeak_SetVoiceByName(b'pt-br')==0
es.espeak_TextToPhonemes.restype=ct.c_char_p
def fonemas(texto):
 frases=[]
 for parte in re.findall(r'[^.!?]+[.!?]',texto):
  sons=''
  for trecho in parte[:-1].split(','):
   p=ct.c_char_p(trecho.strip().encode())
   while p.value:
    sons+=es.espeak_TextToPhonemes(ct.byref(p),1,2).decode()+', '
  frases.append(list(map(ord,sons[:-2]+parte[-1])))
 return frases
linhas=[
 ("E aí, Margul! Pega esse Mac Lixo e leva lá pra aquele plêisson safado.",1.03,1.),
 ("E o que ele pediu?",.98,.89),
 ("Ele pediu um Big Méqui e umas batatinha. E eu dei até uma cuspida de presente!",1.04,1.),
 ("Pô, mas o cara pediu sem molho!",.97,.89),
 ("É, mas eu não pude me conter!",1.03,1.),
 ("Você sai às quatro, né? Bora pro Cine Arte mais tarde?",1.02,.89),
 ("Saio às quatro. Mas e aí, qual é o filme que tá passando lá? Dependendo do que for, topo até se eu tiver que contar moeda pra pagar a meia.",.98,1.),
 ("Ih, nem vi direito... mas acho que tá passando Mocambinho, o Filme.",1.02,.89),
 ("Mocambinho? Sério isso? Que ótima desculpa pra gente não olhar pra tela. Fechado. Às dezesseis e vinte na praça, mas antes a gente fuma um baseado pra entrar no clima.",.98,1.),
 ("Se depender de mim, a gente nem lembra que o filme começou.",1.02,.89)]
for i,(texto,ritmo,tom) in enumerate(linhas):
 if i<5 and '--convite' in sys.argv:continue
 g=so.GenerationConfig();g.speed=ritmo;g.phoneme_codepoints=fonemas(texto)
 if i%2==0:
  g.sid=42
  a=atendente.generate(texto,g)
 else:
  a=tts.generate(texto,g)
 print(i,len(a.samples)/a.sample_rate)
 filtro=f'asetrate={round(a.sample_rate*tom)},aresample=48000,atempo={1/tom},loudnorm=I=-17:TP=-2:LRA=10'
 subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(a.sample_rate),'-ac','1','-i','pipe:0','-af',filtro,'-ar','48000','-ac','1','-c:a','pcm_s16le',f'dados/mac-{i}.wav'],input=array.array('f',a.samples).tobytes(),check=True)
