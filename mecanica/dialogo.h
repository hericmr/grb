// Áudio mono a 48 kHz. A simulação define a posição mesmo com o som desligado.
namespace dialogo {
 constexpr int taxa=48000;
 vector<Sint16> audio;
 atomic<int> alvo{-1};
 void carregar(){
  audio.assign(int(taxa*(RetiradaMac::duracao[0]+RetiradaMac::duracao[1])),0);
  for(int i=0;i<10;i++){
   SDL_AudioSpec spec{};Uint8 *dados=nullptr;Uint32 bytes=0;
   string nome="dados/mac-"+to_string(i)+".wav";
   if(!SDL_LoadWAV(nome.c_str(),&spec,&dados,&bytes))continue;
   int offset=int(((i>=5?RetiradaMac::duracao[0]:0)+RetiradaMac::inicio[i/5][i%5])*taxa);
   if(spec.freq==taxa&&spec.channels==1&&spec.format==AUDIO_S16SYS)
    memcpy(audio.data()+offset,dados,min(size_t(bytes),(audio.size()-offset)*sizeof(Sint16)));
   SDL_FreeWAV(dados);
  }
 }
 void misturar(float *saida,int n){
  static int cursor=-1;
  int t=alvo.load();
  if(t<0){cursor=-1;return;}
  if(cursor<0||abs(cursor-t)>taxa/6)cursor=t;
  for(int i=0;i<n&&cursor<int(audio.size());i++)saida[i]+=audio[cursor++]/32768.f*.84f;
 }
 void legenda(){
  int i=retiradaMac.fala();
  panel(219,538,842,148,17,0x10131e,.93);
  label(retiradaMac.margull()?"NATHAN":"ATENDENTE  •  MACLIXO",249,574,17,retiradaMac.margull()?mint:0xffce52);
  label("Espaço   Pular",947,574,13,white,true);
  if(retiradaMac.cena==1){
   static constexpr const char* convite[][2]={
    {"Você sai às quatro, né?","Bora pro Cine Arte mais tarde?"},
    {"Saio às quatro. Mas e aí, qual é o filme","que tá passando lá?"},
    {"Ih, nem vi direito... mas acho que tá passando","Mocambinho, o Filme."},
    {"Fechado. Às 16h20 na praça — mas antes","a gente fuma um baseado pra entrar no clima."},
    {"Se depender de mim, a gente nem lembra","que o filme começou."},
   };
   auto linhas=convite[i];
   label(linhas[0],640,617,24,white,true);
   label(linhas[1],640,652,24,white,true);
   return;
  }
  if(i==0){
   label("E aí, Nathan! Pega esse MacLixo e leva lá",640,617,24,white,true);
   label("pra aquele playsson safado.",640,652,24,white,true);
  }else if(i==1)label("E o que ele pediu?",640,632,24,white,true);
  else if(i==2){
   label("Ele pediu um BigMac e umas batatinha.",640,617,24,white,true);
   label("E eu dei até uma cuspida de presente!",640,652,24,white,true);
  }else if(i==3)label("Pô, mas o cara pediu sem molho!",640,632,24,white,true);
  else label("É, mas eu não pude me conter!",640,632,24,white,true);
 }
}
