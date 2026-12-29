#include "fisica.h"
#include "tipos_veiculo.h"
#include <Jolt/Jolt.h>
#include <Jolt/RegisterTypes.h>
#include <Jolt/Core/Factory.h>
#include <Jolt/Core/JobSystemSingleThreaded.h>
#include <Jolt/Physics/PhysicsSystem.h>
#include <Jolt/Physics/Body/BodyCreationSettings.h>
#include <Jolt/Physics/Collision/BroadPhase/BroadPhaseLayerInterfaceTable.h>
#include <Jolt/Physics/Collision/BroadPhase/ObjectVsBroadPhaseLayerFilterTable.h>
#include <Jolt/Physics/Collision/ObjectLayerPairFilterTable.h>
#include <Jolt/Physics/Collision/Shape/BoxShape.h>
#include <Jolt/Physics/Collision/Shape/OffsetCenterOfMassShape.h>
#include <Jolt/Physics/Vehicle/VehicleConstraint.h>
#include <Jolt/Physics/Vehicle/WheeledVehicleController.h>
#include <Jolt/Physics/Vehicle/VehicleCollisionTester.h>
#include <memory>
#include <cmath>
namespace fisica {
using namespace JPH;
constexpr float eixo=.71f;
struct Biblioteca{
 Biblioteca(){RegisterDefaultAllocator();Factory::sInstance=new Factory();RegisterTypes();}
 ~Biblioteca(){UnregisterTypes();delete Factory::sInstance;Factory::sInstance=nullptr;}
};
// O trânsito conserva a cor como identificador ao trocar de veículo.
struct Perfil{
 float massa,torque,maxKmh,esterco,aderencia,reducao;
 float freio,solta; // força do freio e quanto a traseira sai na derrapagem
 // Reparto de tracción, cambio, suspensión y altura del centro de masa.
 float frente=.42f,troca=.11f,suspensao=1.72f,amortecimento=.72f,centro=.36f;
 float resposta=5.5f,retorno=8.5f; // volante por segundo
 float potencia=0; // cuánto suelta la trasera el acelerador a fondo en curva
 float giro=1.9f;  // rad/s que busca el freno de mano
};
static Perfil perfilCarro(int tipo){
 switch(tipo){
  // Esportivo: arranca fuerte y suelta la trasera con el acelerador.
  case 1:        return {1060,890,225,.70f,2.75f,.0066f,1.52f,.84f,.34f,.07f,1.95f,.76f,.36f,6.2f,9.5f,.42f,2.3f};
  // Utilitário: pesado y blando, como un SUV.
  case 2:        return {1770,700,165,.58f,1.72f,.0077f,1.58f,.76f,.62f,.15f,1.05f,.46f,.06f,4.3f,7.f,0,1.65f};
  // Celta: ligero, ágil y con la trasera sujeta.
  case celta::tipo:return {950,600,178,.75f,2.50f,.0074f,1.36f,.66f,.60f,.11f,1.45f,.64f,.24f,6.f,10.f,0,2.2f};
  // Gol: esportivo, con respuesta rápida y derrape fácil de sostener.
  case gol::tipo:return {1050,870,218,.72f,2.80f,.0067f,1.52f,.77f,.42f,.09f,1.60f,.70f,.28f,6.3f,9.5f,.12f,2.3f};
  // Força Tática: estable a alta velocidad y con mucho freno.
  case 0x313945: return {1650,1010,196,.62f,2.70f,.0070f,1.62f,.66f,.50f,.10f,1.60f,.84f,.33f,5.2f,9.f,0,1.8f};
  case guarda::tipo:return {1320,800,195,.65f,2.60f,.0070f,1.52f,.68f,.50f,.10f,1.68f,.80f,.34f,5.5f,9.f,0,1.9f};
  case caminhao::base:case caminhao::base+1:case caminhao::base+2:case caminhao::base+3:
   return {2300,820,118,.60f,1.50f,.0084f,1.24f,.72f,.10f,.18f,.98f,.46f,.05f,3.9f,6.5f,0,1.5f};
  case 0x1d86ae: return {1150,620,172,.77f,2.45f,.0074f,1.42f,.70f,.58f,.11f,1.42f,.62f,.23f,5.8f,9.5f,0,2.f}; // compacto azul
  case 0xf7f1e0: return {1290,680,180,.65f,2.20f,.0076f,1.34f,.72f,.50f,.12f,1.32f,.60f,.21f,5.f,8.f,0,1.8f};
  case 0xf1ae26: return {1130,810,208,.70f,2.66f,.0068f,1.46f,.80f,.34f,.09f,1.85f,.76f,.36f,6.f,9.f,.26f,2.05f};
  case 0x41526b: return {1480,760,186,.63f,2.15f,.0076f,1.36f,.74f,.40f,.12f,1.22f,.58f,.18f,4.8f,8.f,.06f,1.7f};
  case 0x8f4541: return {1550,650,164,.60f,1.80f,.0080f,1.40f,.78f,.25f,.16f,1.10f,.48f,.12f,4.4f,7.f,.22f,1.8f};
  // Perua: larga y blanda, derrapa con facilidad, como una camioneta.
  case 0x235954: return {1600,790,175,.60f,1.66f,.0077f,1.46f,.80f,.24f,.13f,1.f,.40f,.05f,4.6f,7.f,.30f,1.85f};
  // Flota importada: un carácter por modelo.
  case frota::base+frota::Uno: return {900,540,168,.76f,2.35f,.0075f,1.34f,.68f,.62f,.12f,1.36f,.58f,.28f,5.8f,9.5f,0,2.1f};
  case frota::base+frota::Civic: return {1230,790,206,.69f,2.68f,.0069f,1.50f,.68f,.60f,.09f,1.70f,.76f,.32f,6.f,9.5f,0,2.f};
  case frota::base+frota::Corolla: return {1330,740,196,.65f,2.45f,.0072f,1.48f,.66f,.60f,.10f,1.34f,.66f,.26f,5.2f,8.6f,0,1.85f};
  case frota::base+frota::Hilux: return {1900,980,176,.57f,1.62f,.0077f,1.50f,.76f,.45f,.14f,1.18f,.50f,.12f,4.4f,7.f,.12f,1.65f};
  case frota::base+frota::Kombi: return {1350,480,132,.62f,1.60f,.0082f,1.30f,.74f,.30f,.17f,1.02f,.46f,.05f,4.2f,6.8f,0,1.6f};
  case frota::base+frota::BMW: return {1180,840,214,.71f,2.55f,.0067f,1.50f,.82f,.22f,.09f,1.72f,.74f,.32f,6.f,9.3f,.40f,2.2f};
  case frota::base+frota::Porsche: return {1120,1010,238,.68f,3.00f,.0064f,1.66f,.80f,.26f,.06f,2.05f,.84f,.40f,6.4f,9.8f,.30f,2.2f};
  case frota::base+frota::Palio: return {980,610,174,.74f,2.42f,.0074f,1.38f,.67f,.61f,.11f,1.42f,.62f,.23f,5.8f,9.6f,0,2.1f};
  case frota::base+frota::Camaro: return {1650,1330,232,.63f,2.50f,.0067f,1.56f,.86f,.20f,.08f,1.62f,.70f,.30f,5.3f,8.5f,.40f,2.05f};
  default:       return {1320,770,195,.66f,2.36f,.0073f,1.40f,.75f,.42f,.11f,1.45f,.64f,.25f};
 }
}
struct Simulacao{
 Perfil perfil;
 Ajustes cfg;
 float raioRoda;
 BroadPhaseLayerInterfaceTable camadas{2,2};
 ObjectLayerPairFilterTable pares{2};
 std::unique_ptr<ObjectVsBroadPhaseLayerFilterTable> filtro;
 TempAllocatorImpl temp{4*1024*1024};
 JobSystemSingleThreaded tarefas{512};
 PhysicsSystem mundo;
 Body *carro;
 Ref<VehicleConstraint> veiculo;
 WheeledVehicleController* controle;
 double origemX,origemY;
 float direcao=0,pisada=0;
 float solto=0;         // 0 com a traseira presa, 1 em derrapagem
 bool freando=false;
 float chiado=0;
 static constexpr int maxProximos=12;
 Body* proximos[maxProximos]{};
 int quantidade=0;
 // Coordenadas locais de Jolt: X à esquerda, Y para cima, Z à frente.
 Vec3 ponto(double x,double y,float h){return Vec3(float(origemY-y),h,float(x-origemX));}
 Body *caixa(Vec3 meio,Vec3 p,Quat q,EMotionType t,float massa=0){
  RefConst<Shape> forma=new BoxShape(meio);
  if(massa>0)forma=new OffsetCenterOfMassShape(forma,Vec3(0,-perfil.centro,0));
  BodyCreationSettings s(forma,p,q,t,t==EMotionType::Dynamic?1:0);
  s.mFriction=1.15f;s.mRestitution=cfg.rebote;s.mLinearDamping=cfg.arrasto;
  if(massa>0){
   s.mOverrideMassProperties=EOverrideMassProperties::CalculateInertia;
   s.mMassPropertiesOverride.mMass=massa;s.mMaxLinearVelocity=perfil.maxKmh/3.6f;s.mAllowSleeping=false;
   s.mMotionQuality=EMotionQuality::LinearCast;
  }
  auto &bi=mundo.GetBodyInterface();
  auto b=bi.CreateBody(s);
  bi.AddBody(b->GetID(),t==EMotionType::Static?EActivation::DontActivate:EActivation::Activate);
  return b;
 }
 Simulacao(double x,double y,double rumo,int tipo,const Ajustes &op):perfil(perfilCarro(tipo)),cfg(op),raioRoda(tipo==celta::tipo?.33f:.36f),origemX(x),origemY(y){
  if(cfg.velocidade)perfil.maxKmh=cfg.velocidade;
  if(cfg.massa)perfil.massa=cfg.massa;
  if(cfg.torque)perfil.torque=cfg.torque;
  if(cfg.frente>=0)perfil.frente=cfg.frente;
  if(cfg.centro>=0)perfil.centro=cfg.centro;
  if(cfg.troca)perfil.troca=cfg.troca;
  if(cfg.suspensao)perfil.suspensao=cfg.suspensao;
  if(cfg.amortecimento)perfil.amortecimento=cfg.amortecimento;
  if(cfg.resposta)perfil.resposta=cfg.resposta;
  if(cfg.retorno)perfil.retorno=cfg.retorno;
  if(cfg.esterco){
   float limite=cfg.esterco*.01745329252f;
   perfil.reducao*=std::max(1.f,limite/perfil.esterco);
   perfil.esterco=limite;
  }
  perfil.reducao*=cfg.reducao;
  camadas.MapObjectToBroadPhaseLayer(0,BroadPhaseLayer(0));
  camadas.MapObjectToBroadPhaseLayer(1,BroadPhaseLayer(1));
  pares.EnableCollision(0,1);
  filtro=std::make_unique<ObjectVsBroadPhaseLayerFilterTable>(camadas,2,pares,2);
  mundo.Init(64,0,256,128,camadas,*filtro,pares);
  mundo.SetGravity(Vec3(0,-cfg.gravidade,0));
  caixa({26000,.5f,26000},{0,-.5f,0},Quat::sIdentity(),EMotionType::Static);
  carro=caixa({.94f,.51f,2.21f},{0,eixo,0},Quat::sRotation(Vec3::sAxisY(),float(-rumo)),EMotionType::Dynamic,perfil.massa);
  VehicleConstraintSettings v;
  for(int i=0;i<4;i++){
   auto w=new WheelSettingsWV;
   float meiaBitola=tipo==celta::tipo?.80f:.84f;
   w->mPosition={i%2?-meiaBitola:meiaBitola,0,i<2?1.38f:-1.38f};
   w->mRadius=raioRoda;w->mWidth=tipo==celta::tipo?.213f:.28f;
   w->mSuspensionMinLength=.16f;w->mSuspensionMaxLength=.435f;
   w->mSuspensionSpring.mFrequency=perfil.suspensao;
   w->mSuspensionSpring.mDamping=perfil.amortecimento;
   w->mMaxSteerAngle=i<2?perfil.esterco:0;
   // Pico antecipado e queda suave de força mesmo sob esterço prolongado.
   float grip=.86f*perfil.aderencia*cfg.aderencia*(i<2?1.f:1.13f/cfg.derrapagem);
   w->mLateralFriction.Clear();
   w->mLateralFriction.AddPoint(0,0);
   w->mLateralFriction.AddPoint(2.2f,grip);
   w->mLateralFriction.AddPoint(18,grip*.91f);
   w->mLongitudinalFriction.Clear();
   w->mLongitudinalFriction.AddPoint(0,0);
   w->mLongitudinalFriction.AddPoint(.06f,1.42f*cfg.tracao);
   w->mLongitudinalFriction.AddPoint(.2f,1.21f*cfg.tracao);
   float reforcoFreio=2.6f*perfil.freio;
   w->mMaxBrakeTorque*=cfg.freio*reforcoFreio;
   w->mMaxHandBrakeTorque*=cfg.mao*reforcoFreio;
   if(i<2)w->mMaxHandBrakeTorque=0;
   v.mWheels.push_back(w);
  }
  auto c=new WheeledVehicleControllerSettings;
  v.mController=c;c->mEngine.mMaxTorque=perfil.torque*cfg.aceleracao;
  c->mTransmission.mSwitchTime=perfil.troca;c->mTransmission.mClutchReleaseTime=.12f;c->mTransmission.mShiftUpRPM=5000;
  c->mDifferentials.resize(2);
  for(int i=0;i<2;i++){
   auto &d=c->mDifferentials[i];d.mLeftWheel=i*2;d.mRightWheel=i*2+1;d.mEngineTorqueRatio=i?1-perfil.frente:perfil.frente;
   VehicleAntiRollBar bar;bar.mLeftWheel=i*2;bar.mRightWheel=i*2+1;v.mAntiRollBars.push_back(bar);
  }
  veiculo=new VehicleConstraint(*carro,v);
  controle=static_cast<WheeledVehicleController*>(veiculo->GetController());
  veiculo->SetVehicleCollisionTester(new VehicleCollisionTesterRay(1));
  // A aderência muda com o que o carro faz: mais forte na freada, e menor na
  // traseira enquanto ela está solta.
  veiculo->SetCombineFriction([this](uint roda,float &longo,float &lado,const Body &chao,const SubShapeID &){
   float base=chao.GetFriction();
   longo=std::sqrt(longo*base)*(freando?perfil.freio:1.f);
   lado=std::sqrt(lado*base);
   if(roda>=2)lado*=1-std::min(.9f,perfil.solta*cfg.derrapagem)*solto;
  });
  mundo.AddConstraint(veiculo);mundo.AddStepListener(veiculo);
 }
 void retirar(Body *b){
  auto &bi=mundo.GetBodyInterface();auto id=b->GetID();bi.RemoveBody(id);bi.DestroyBody(id);
 }
 ~Simulacao(){mundo.RemoveStepListener(veiculo);mundo.RemoveConstraint(veiculo);veiculo=nullptr;}
};
static std::unique_ptr<Simulacao>& sim(){
 static Biblioteca lib;
 static std::unique_ptr<Simulacao> valor;
 return valor;
}
void iniciar(double x,double y,double a,int tipo,const Ajustes &op){sim().reset();sim()=std::make_unique<Simulacao>(x,y,a,tipo,op);}
void ajustar(int tipo,const Ajustes &op){
 if(!sim())return;
 auto &s=*sim();
 auto p=s.carro->GetPosition();auto q=s.carro->GetRotation();
 auto v=s.carro->GetLinearVelocity(),w=s.carro->GetAngularVelocity();
 float rodas[4],direcao=s.direcao,soltoAntes=s.solto;
 for(int i=0;i<4;i++)rodas[i]=s.veiculo->GetWheel(i)->GetAngularVelocity();
 iniciar(s.origemX,s.origemY,0,tipo,op);
 auto &novo=*sim();novo.direcao=direcao;novo.solto=soltoAntes;
 novo.mundo.GetBodyInterface().SetPositionAndRotation(novo.carro->GetID(),p,q,EActivation::Activate);
 novo.carro->SetLinearVelocityClamped(v);novo.carro->SetAngularVelocity(w);
 for(int i=0;i<4;i++)novo.veiculo->GetWheel(i)->SetAngularVelocity(rodas[i]);
}
void vizinhos(const Obstaculo* dados,int n){
 auto &s=*sim();auto &bi=s.mundo.GetBodyInterface();
 n=std::min(n,s.maxProximos);
 for(int i=n;i<s.quantidade;i++){s.retirar(s.proximos[i]);s.proximos[i]=nullptr;}
 for(int i=0;i<n;i++){
  auto &d=dados[i];auto &b=s.proximos[i];
  Vec3 p=s.ponto(d.x,d.y,.74f),meio(float(d.largura*.5),.65f,float(d.comprimento*.5));
  Quat q=Quat::sRotation(Vec3::sAxisY(),float(-d.rumo));
  if(b&&static_cast<const BoxShape*>(b->GetShape())->GetHalfExtent()!=meio){s.retirar(b);b=nullptr;}
  if(!b)b=s.caixa(meio,p,q,EMotionType::Kinematic);
  bi.SetPositionAndRotation(b->GetID(),p,q,EActivation::Activate);
  bi.SetLinearVelocity(b->GetID(),q*Vec3(0,0,float(d.vel)));
 }
 s.quantidade=n;
}
void parar(){
 if(!sim())return;
 auto &s=*sim();s.carro->SetLinearVelocity(Vec3::sZero());s.carro->SetAngularVelocity(Vec3::sZero());
 for(auto w:s.veiculo->GetWheels())w->SetAngularVelocity(0);
}
void bater(double x,double y,double a,double impulso){
 auto &s=*sim();
 auto vel=s.carro->GetLinearVelocity();parar();
 s.mundo.GetBodyInterface().SetPositionAndRotation(s.carro->GetID(),s.ponto(x,y,eixo),Quat::sRotation(Vec3::sAxisY(),float(-a)),EActivation::Activate);
 s.carro->SetLinearVelocity(vel*-.16f+Vec3(0,float(std::abs(impulso)*.65),0));
 s.carro->SetAngularVelocity(s.carro->GetRotation()*Vec3(0,0,float(impulso)));
}
Estado passo(double dt,double pedal,double volante,bool mao){
 auto &s=*sim();auto b=s.carro;
 Vec3 local=b->GetRotation().Conjugated()*b->GetLinearVelocity();
 float vel=local.GetZ();
 // Ângulo entre o rumo do carro e o caminho que ele faz. Positivo em curva à direita.
 float deriva=vel>4?std::atan2(local.GetX(),vel):0;
 float passada=float(dt);
 float dentro=float(volante)*deriva>0?std::abs(float(volante)):0; // volante hacia la curva
 float gas=std::max(0.f,float(pedal)),lado=std::abs(deriva);
 // El freno de mano suelta la trasera. Después manda el acelerador: a fondo
 // la mantiene, a medio gas la cierra y sin gas el coche se endereza.
 float alvo=0;
 if(mao&&vel>5)alvo=1;
 else if(gas>.2f&&vel>6){
  if(s.solto>.45f&&lado>.10f)alvo=dentro*(.38f+.36f*gas);
  // Los coches de trasera viva también se sueltan solo con gas, a velocidad media.
  float media=std::clamp((vel-6)/3,0.f,1.f)*std::clamp((25-vel)/8,0.f,1.f);
  alvo=std::max(alvo,s.perfil.potencia*media*std::clamp((gas*std::abs(s.direcao)-.7f)/.3f,0.f,1.f));
 }
 s.solto+=std::clamp(alvo-s.solto,-2.4f*passada,7.f*passada);
 // Filtra o comando antes de aplicar o limite para a velocidade atual.
 float taxa=volante==0?s.perfil.retorno:(volante*s.direcao<0?1.6f:1.f)*s.perfil.resposta;
 // Rápido, el volante va más despacio: un toque corto corrige sin sacudir el coche.
 if(mao)taxa*=1.6f;else if(volante!=0)taxa/=1+std::abs(vel)/70;
 float delta=passada*taxa;
 s.direcao+=std::clamp(float(volante)-s.direcao,-delta,delta);
 // Curva progresiva: suave cerca del centro y completa al final del recorrido.
 float curva=s.direcao*(.32f+.68f*std::abs(s.direcao));
 float esterco=curva/(1+s.perfil.reducao*vel*vel);
 // Na derrapagem, as rodas da frente buscam o caminho do carro, como um
 // contraesterço leve. O volante do jogador manda por cima.
 float ajuda=std::max(s.solto,std::clamp((lado-.14f)/.2f,0.f,1.f));
 esterco=std::clamp(esterco-.75f*ajuda*deriva/s.perfil.esterco,-1.f,1.f);
 Vec3 giro=b->GetAngularVelocity();
 // Freno de mano arcade: lleva el coche hacia un giro fijo para doblar esquinas.
 if(mao&&vel>5&&std::abs(s.direcao)>.3f&&lado<.75f){
  float quer=-s.direcao*s.perfil.giro*std::min(1.f,vel/9);
  if((quer-giro.GetY())*quer>0){giro.SetY(giro.GetY()+std::clamp(quer-giro.GetY(),-6*passada,6*passada));b->SetAngularVelocity(giro);}
 }
 // Perto de rodar, segura o giro. Sin freno de mano, el tope depende de cuánto
 // suelta la trasera cada vehículo; en derrape sostenido vuelve a ser amplio.
 float firme=std::min(.58f,.07f+1.2f*s.perfil.potencia),livre=std::clamp((s.solto-.2f)/.3f,0.f,1.f);
 float excesso=lado-(mao?.80f:firme+(.58f-firme)*livre);
 if(excesso>0&&giro.GetY()*deriva<0){
  giro.SetY(giro.GetY()*std::max(0.f,1-passada*14*std::min(1.f,excesso/.25f)));b->SetAngularVelocity(giro);
 }
 bool freio=vel*pedal<-.3f;
 // O pedal do freio desce em um décimo de segundo.
 s.pisada=freio?std::min(float(std::abs(pedal)),s.pisada+10*passada):0;
 s.freando=freio&&!mao;
 s.controle->SetDriverInput(freio||mao||(vel<-s.cfg.re/3.6f&&pedal<0)?0:float(pedal),esterco,freio?s.pisada:(!pedal&&std::abs(vel)<.6f?.6f:0),mao?1.f:0);
 s.mundo.Update(float(dt),1,&s.temp,&s.tarefas);
 auto p=b->GetPosition();auto q=b->GetRotation();
 auto frente=q*Vec3::sAxisZ(),esq=q*Vec3::sAxisX(),cima=q*Vec3::sAxisY();
 Estado e;
 e.x=s.origemX+p.GetZ();e.y=s.origemY-p.GetX();e.rumo=std::atan2(-frente.GetX(),frente.GetZ());
 e.vel=frente.Dot(b->GetLinearVelocity());e.altura=p.GetY()-eixo;
 e.rolagem=std::atan2(-esq.GetY(),cima.GetY());e.arfagem=-std::asin(std::clamp(frente.GetY(),-1.f,1.f));
 e.rpm=s.controle->GetEngine().GetCurrentRPM();e.marcha=s.controle->GetTransmission().GetCurrentGear();
 e.deriva=deriva;e.solto=s.solto;e.motor=s.perfil.torque/s.perfil.massa;
 // Chirrido según lo que resbala cada rueda, de lado o a lo largo.
 float resbalo=0;
 if(std::abs(e.vel)>3)for(auto w:s.veiculo->GetWheels())if(w->HasContact()){
  auto r=static_cast<WheelWV*>(w);
  float l=std::clamp((std::abs(r->mLateralSlip)*57.2958f-7)/16,0.f,1.f);
  float c=std::clamp((std::abs(r->mLongitudinalSlip)-.2f)/.8f,0.f,1.f);
  resbalo+=.25f*std::max(l,.45f*c);
 }
 s.chiado+=(resbalo-s.chiado)*std::min(1.f,12*passada);if(std::abs(e.vel)<1)s.chiado=0;e.chiado=s.chiado;
 for(int i=0;i<4;i++){
  auto w=s.veiculo->GetWheel(i);
  e.rodas[i]={eixo-w->GetSuspensionLength()-(s.raioRoda+.01f),-w->GetRotationAngle(),-w->GetSteerAngle()};
 }
 return e;
}
}
