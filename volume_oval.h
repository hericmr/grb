// Volumes arredondados para a estatuária, em coordenadas do pedestal.
void oval(double x,double y,double z,double a,double b,double c,int cor){
 for(int j=0;j<6;j++){
  glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=10;i++)for(int k:{j,j+1}){
   double t=PI*(k/6.-.5);
   P n=dir(i*PI/5)*cos(t);
   color(cor,.86+.24*sin(t)-.13*n.x+.12*n.y);
   v({x+a*n.x,y+b*n.y},z+c*sin(t));
  }
  glEnd();
 }
}
