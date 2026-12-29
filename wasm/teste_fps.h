void testarFPS(){
 sessao();celular.fechar();reset();driving=false;park=pos-dir(angle)*12;
 auto teclaRapida=[](int k){tecla(k,1);tecla(k,0);};
 assert(!emPrimeira());
 teclaRapida('c');assert(!emPrimeira());
 for(int k=1;k<=2;k++){
  teclaRapida('0'+k);
  assert(emPrimeira());
  quadro(.02,960,540);
  assert(glGetError()==GL_NO_ERROR);
  auto m=miraAtual();
  assert(m.primeira&&m.recuo==0&&m.lado==0&&(m.ponto(0)-pos).len()<1e-6);
  assert((campo.olho-pos).len()<.001&&abs(m.altura(0)-1.62)<.01);
 }
 for(int i=3;i<=armas::total;i++){
  teclaRapida('7');assert(weapon==i&&emPrimeira()&&roundsLeft[i]==capacity[i]);
  quadro(.02,960,540);assert(glGetError()==GL_NO_ERROR);
 }
 teclaRapida('7');assert(!weapon&&!emPrimeira());
 teclaRapida('2');assert(weapon==2&&emPrimeira());
 int antes=roundsLeft[2];
 teclaRapida(32);assert(pe.vz>0&&roundsLeft[2]==antes);
 teclaRapida(7);assert(roundsLeft[2]==antes-1);
 teclaRapida('r');assert(reloadTime>0);
 mirar(0,-1000);assert(pe.inclinacao>1);
 quadro(.02,960,540);assert(glGetError()==GL_NO_ERROR);
 driving=true;assert(!emPrimeira());driving=false;assert(emPrimeira());
 teclaRapida('0');assert(!weapon&&!emPrimeira()&&pe.inclinacao<=.62);
 cerr<<"Câmera automática em 3ª pessoa e 1ª pessoa ao equipar arma OK"<<endl;
}
