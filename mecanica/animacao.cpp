#include "animacao.h"
#include <ozz/animation/runtime/blending_job.h>
#include <ozz/base/maths/soa_transform.h>
#include <algorithm>
#include <cmath>
// Oito juntas, em duas faixas de quatro transformações de Ozz. Todos os
// ângulos locais são ao redor do eixo transversal do personagem.
Postura misturar(double fase,double movimento,double corrida,double agachado,double salto){
 using namespace ozz;
 using namespace ozz::math;
 using Job=animation::BlendingJob;
 SoaTransform repouso[2]={SoaTransform::identity(),SoaTransform::identity()},saida[2],poses[5][2];
 Job::Layer camadas[5];Job job;
 double emPe=(1-agachado)*(1-salto);
 double pesos[]={emPe*(1-movimento),emPe*movimento*(1-corrida),emPe*movimento*corrida,agachado*(1-salto),salto};
 for(int i=0;i<5;i++){
  float seno[8],cosseno[8];
  for(int lado=0;lado<2;lado++){
   double f=fase+lado*3.14159265;
   double s=sin(f),flex=std::max(0.,cos(f));
   double posesLocais[5][4]={
    {-3,6,3,-8},
    {-10-27*s,15+31*flex,24*s,-24},
    {-15-48*s,27+61*flex,46*s+12,-65},
    {-50-14*s*movimento,100+8*s*movimento,29+15*s*movimento,-50},
    {lado?-14.:-62.,lado?54.:92.,lado?-61.:36.,-45}
   };
   for(int j=0;j<4;j++){
    double a=posesLocais[i][j]*.00872664625997;
    seno[j*2+lado]=float(sin(a));cosseno[j*2+lado]=float(cos(a));
   }
  }
  for(int j=0;j<2;j++){
   auto &p=poses[i][j];p=repouso[j];
   p.rotation.y=simd_float4::LoadPtrU(seno+4*j);
   p.rotation.w=simd_float4::LoadPtrU(cosseno+4*j);
  }
  camadas[i].weight=float(pesos[i]);camadas[i].transform=make_span(poses[i]);
 }
 job.layers=make_span(camadas);job.rest_pose=make_span(repouso);job.output=make_span(saida);
 if(!job.Run())return {};
 float s[8],c[8];double graus[8];
 for(int j=0;j<2;j++){
  StorePtrU(saida[j].rotation.y,s+4*j);StorePtrU(saida[j].rotation.w,c+4*j);
 }
 for(int j=0;j<8;j++)graus[j]=atan2(s[j],c[j])*114.591559;
 return {{graus[0],graus[1]},{graus[2],graus[3]},{graus[4],graus[5]},{graus[6],graus[7]},.294*agachado};
}
