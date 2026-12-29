namespace uniformePM {
void agente(P p,double a,double fase,double ritmo,bool pistola=true,bool caido=false,double preparo=0,double golpe=0,bool semCabeca=false,double altura=0,int capacete=0,bool guarda=false){
 pessoas::Farda farda(guarda);
 Postura pose=misturar(fase,min(1.,ritmo*2.5),clamp((ritmo-.45)*1.82,0.,1.),0,0);
 if(!pistola&&!caido){
  // Levantar o cassetete, golpear e recolher o braço.
  double carga=preparo>0?clamp(1-preparo/.38,0.,1.):0;
  double bater=golpe/.23;
  pose.braco[1]=-24-46*carga-42*bater;
  pose.cotovelo[1]=-21-86*carga+13*bater;
  glPushMatrix();glTranslated(p.x,p.y,basePessoa(p,false,-1));glRotated(a*180/PI,0,0,1);
  double escala=escalaPessoa(8);glScaled(1,escala,escala);
  glTranslated(0,.245,1.366);glRotated(pose.braco[1],0,1,0);
  glTranslated(0,0,-.268);glRotated(pose.cotovelo[1],0,1,0);
  glTranslated(.02,0,-.306);glRotated(85+58*bater,0,1,0);
  cylinder({},-.11,.49,.023,.019,0x191d24,10);
  cylinder({},-.12,-.09,.03,.03,0x303744,10);
  cylinder({},.055,.077,.038,.038,0x353c44,10);
  glPopMatrix();
 }
 person(p,a,0,8,pistola&&!caido?1:0,caido,&pose,altura,false,-1,semCabeca,capacete,false,false,true);
}
}
