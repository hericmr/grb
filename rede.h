// Protocolo de sala: registros ASCII terminados em LF, sem tráfego no modo solo.
#ifdef SANTOS_WEB

#else
#include <arpa/inet.h>
#include <sys/socket.h>
#include <netinet/tcp.h>
#include <sys/wait.h>
#include <sys/prctl.h>
#include <ifaddrs.h>
#include <poll.h>
#include <spawn.h>
#include <unistd.h>
#include <fcntl.h>
#endif
constexpr int PORT=27840,MAX_PLAYERS=8;
double tickTime(){return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();}
bool goodName(const string &s){
 return !s.empty()&&s.size()<=14&&s.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")==string::npos;
}
bool goodPin(const string &s){return s.size()==6&&s.find_first_not_of("0123456789")==string::npos;}
// Mesmos limites do terreno jogável, inclusive São Vicente, a oeste de X = 0.
bool inCity(P p){return p.x>=terreno::minX&&p.x<=terreno::maxX&&p.y>=terreno::minY&&p.y<=terreno::maxY;}
struct Pose{
 P p,carPos;double a=0,carAngle=0,v=0;bool wheel=true;int gun=0;
 bool read(istream &in){
  return (in>>p.x>>p.y>>a>>wheel>>carPos.x>>carPos.y>>carAngle>>v>>gun)
   &&inCity(p)&&inCity(carPos)&&abs(a)<1e6&&abs(carAngle)<1e6&&abs(v)<=51&&gun>=0&&gun<=armas::total;
 }
 void write(ostream &out)const{
  out<<p.x<<" "<<p.y<<" "<<a<<" "<<wheel<<" "<<carPos.x<<" "<<carPos.y<<" "<<carAngle<<" "<<v<<" "<<gun;
 }
};
#ifdef SANTOS_WEB
struct Link{string output;};
#else
struct Link{
 int fd=-1;string input,output;
 double lastRead=tickTime();
 void drop(){if(fd>=0)::close(fd);fd=-1;input.clear();output.clear();}
 void attach(int s){
  drop();fd=s;lastRead=tickTime();int yes=1;
  setsockopt(fd,IPPROTO_TCP,TCP_NODELAY,&yes,sizeof yes);
 }
 bool flush(){
  if(output.size()>196608)return false;
  if(output.empty())return true;
  ssize_t n=send(fd,output.data(),output.size(),MSG_NOSIGNAL|MSG_DONTWAIT);
  if(n>0)output.erase(0,n);
  return n>=0||errno==EAGAIN||errno==EWOULDBLOCK||errno==EINTR;
 }
 template<class F>bool pump(F handle,size_t maxLen,int budget){
  char buf[16384];
  for(int i=0;i<budget;i++){
   ssize_t n=recv(fd,buf,sizeof buf,MSG_DONTWAIT);
   if(n==0)return false;
   if(n<0)return errno==EAGAIN||errno==EWOULDBLOCK||errno==EINTR;
   input.append(buf,n);lastRead=tickTime();
   size_t start=0,end;
   while((end=input.find('\n',start))!=string::npos){
    if(end-start>maxLen||!handle(input.substr(start,end-start)))return false;
    start=end+1;
   }
   input.erase(0,start);if(input.size()>maxLen)return false;
  }
  return true;
 }
};
#endif
struct Remote:Pose{
 int motorista=-1;
 int id=0,hp=100,score=0,appearance=0;string name;
 P shown;double yaw=0;
};
const int colors[]={0xda2922,0x169bdb,0xffae31,0x47b295,0x934ad0,0xff702d,0x4169bb,0xe2decb};
int carona=-1;
int myID=-1,myHP=100,myScore=0;
map<int,Remote> others;
bool online(){return myID>=0;}
double roomTime=0,idadeFrame=0,tempoTransito=-1;
void sendShot(double range);
bool nearPlayers(P p,double radius);
