// Negotiated-congestion grid router. Layers: 0=F 1=In2(3V3 plane + optional) 2=B. GND/3V3 pads drop vias to planes.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <map>
#include <queue>
#include <algorithm>
using namespace std;
const double S=.1;const int NX=326,NY=271,NL=4,A=NX*NY,NV=A*NL;const double BW=32.45,BH=27;
const double CL=.1,VR=.225,VH=.1,HC=.2; // clearance, via radius, hole radius, hole clearance
float HI=.03;int I2C=2;double HW[2]={.05,.125};
struct Pad{string ref,n,net;int side,np;double x0,y0,x1,y1;};vector<Pad>P;
int own[3][NV]; /* class0,1 track; 2 via(first A) : 0 free, id, -1 blocked*/
int occ[3][NV];float hist[3][NV];
int in2cost=0;
struct Net{string n;int cls;int plane;vector<int>p;vector<vector<int>>groups;};vector<Net>N;map<string,int>ni;
struct Conn{int net;int viaPad;vector<vector<int>>paths;vector<char>dummy;vector<int>cells;vector<int>vias;};
double dr(double x,double y,const Pad&p){double dx=max(max(p.x0-x,x-p.x1),0.),dy=max(max(p.y0-y,y-p.y1),0.);return sqrt(dx*dx+dy*dy);}
void mark(int c,int l,int id,const Pad&p,double m){int i0=max(0,(int)floor((p.x0-m)/S)),i1=min(NX-1,(int)ceil((p.x1+m)/S)),j0=max(0,(int)floor((p.y0-m)/S)),j1=min(NY-1,(int)ceil((p.y1+m)/S));
 for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++)if(dr(i*S,j*S,p)<m-.0005){int k=(c==2?0:l*A)+j*NX+i;int&o=own[c][k];if(id<0)o=-1;else if(o==0)o=id;else if(o!=id)o=-1;}}
double edge(double x,double y){double d=min(min(x,BW-x),min(y,BH-y)); // rounded corners, notch
 if(x<1.55)d=min(d,y>=9.35?y-9.35:-1.);else if(y<9.35)d=min(d,x-1.55); if(x>=1.55&&y>=9.35&&x<4){double e=hypot(x-1.55,y-9.35);d=min(d,max(e,0.));}
 double r=1.4;auto c=[&](double cx,double cy,int sx,int sy){if((x-cx)*sx>0&&(y-cy)*sy>0)d=min(d,r-hypot(x-cx,y-cy));};c(BW-r,r,1,-1);c(BW-r,BH-r,1,1);c(r,BH-r,-1,1);return d;}
vector<pair<int,int>>sT[3],sV[2];// stamps: track(cls) centre -> cells blocked for cls c' ; 
vector<pair<int,int>>disk(double r){vector<pair<int,int>>v;int n=ceil(r/S);for(int j=-n;j<=n;j++)for(int i=-n;i<=n;i++)if(hypot(i,j)*S<r-.0005)v.push_back({i,j});return v;}
vector<pair<int,int>>TT[2][2],TV[2],VT[2],VV;
void stamp(int k,int cls,int d){int l=k/A,q=k%A,x=q%NX,y=q/NX;for(int c=0;c<2;c++)for(auto&o:TT[cls][c]){int i=x+o.first,j=y+o.second;if(i>=0&&i<NX&&j>=0&&j<NY)occ[c][l*A+j*NX+i]+=d;}
 for(auto&o:TV[cls]){int i=x+o.first,j=y+o.second;if(i>=0&&i<NX&&j>=0&&j<NY)occ[2][j*NX+i]+=d;}}
void stampV(int q,int d){int x=q%NX,y=q/NX;for(int l=0;l<NL;l++)for(int c=0;c<2;c++)for(auto&o:VT[c]){int i=x+o.first,j=y+o.second;if(i>=0&&i<NX&&j>=0&&j<NY)occ[c][l*A+j*NX+i]+=d;}
 for(auto&o:VV){int i=x+o.first,j=y+o.second;if(i>=0&&i<NX&&j>=0&&j<NY)occ[2][j*NX+i]+=d;}}
struct Route{vector<pair<int,int>>seg;/*cell,cls*/vector<int>via;vector<vector<int>>path;vector<int>pc;};vector<Route>RT;
float dist[NV];int par[NV];int seen[NV],st=0;float pres=.5;
bool isep(const Pad&p){double w=p.x1-p.x0,h=p.y1-p.y0;return p.ref[0]=='U'&&min(w,h)>.8&&max(w,h)>1.3;}
int cellof(const Pad&p,vector<int>&out,int l){int c=0;double w=p.x1-p.x0,h=p.y1-p.y0,rr=(p.ref[0]=='T'&&p.ref[1]=='P')?min(w,h)/2:.25*min(w,h);for(int i=ceil((p.x0+.02)/S);i*S<=p.x1-.02;i++)for(int j=ceil((p.y0+.02)/S);j*S<=p.y1-.02;j++)if(i>=0&&j>=0&&i<NX&&j<NY){if(p.ref=="L1"&&(p.n=="1"?i*S>p.x0+.7:i*S<p.x1-.7))continue;double u=max(max(p.x0+rr-i*S,i*S-p.x1+rr),0.),v=max(max(p.y0+rr-j*S,j*S-p.y1+rr),0.);if(hypot(u,v)>rr-.02)continue;out.push_back(l*A+j*NX+i);c++;}return c;}
float fld[NV];bool noisy=false;
vector<vector<int>>PC;bool allowIn2=true;
// search from src cells; goal: flag array or plane via
vector<char>goal;long fails=0;char nvv[A];void nearv(int q,int on){int x=q%NX,y=q/NX;for(int j=-4;j<=4;j++)for(int i=-4;i<=4;i++)if(hypot(i,j)<4.5){int a=x+i,b=y+j;if(a<0||b<0||a>=NX||b>=NY)continue;int k=b*NX+a;if(!on)nvv[k]=0;else if(!i&&!j)nvv[k]=2;else if(nvv[k]!=2)nvv[k]=1;}}
int search(int id,int cls,const vector<int>&src,bool toPlane,vector<int>&path,int ban){ st++;typedef pair<float,int>Q;priority_queue<Q,vector<Q>,greater<Q>>q;
 for(int k:src){dist[k]=0;par[k]=-1;seen[k]=st;q.push({0,k});}
 static const int dx[8]={1,-1,0,0,1,1,-1,-1},dy[8]={0,0,1,-1,1,-1,1,-1};
 while(!q.empty()){auto t=q.top();q.pop();int k=t.second;if(t.first>dist[k])continue;int l=k/A,c=k%A,x=c%NX,y=c/NX;
  if(toPlane){ if(k<0)break;}
  if(!toPlane&&goal[k]){while(k>=0){path.push_back(k);k=par[k];}return 1;}
  // plane goal represented by virtual cost: try via
  bool vok=(own[2][c]==0||own[2][c]==id)&&nvv[c]!=1;
  if(vok){float vc=(8+hist[2][c])*(1+pres*(occ[2][c]>0));
   if(toPlane){ // encode goal as special node: use layer1 cell with par, immediate finish by pushing marker
     int g=1*A+c;if(l!=1){float nd=t.first+vc;if(seen[g]!=st||nd<dist[g]){seen[g]=st;dist[g]=nd;par[g]=k;q.push({nd,g});}}
     else {while(k>=0){path.push_back(k);k=par[k];}return 1;}
   } else for(int m=0;m<NL;m++)if(m!=l){if(m==1&&!allowIn2)continue;int g=m*A+c;if(own[cls][g]!=0&&own[cls][g]!=id)continue;float nd=t.first+vc;if(seen[g]!=st||nd<dist[g]){seen[g]=st;dist[g]=nd;par[g]=k;q.push({nd,g});}}}
  if(l==1&&(toPlane||!allowIn2))continue;
  for(int d=0;d<8;d++){int i=x+dx[d],j=y+dy[d];if(i<0||j<0||i>=NX||j>=NY)continue;int g=l*A+j*NX+i;int o=own[cls][g];if(o!=0&&o!=id)continue;
   float b=(d<4?1:1.42f)*(l==1?1.f:l==2?2.5f:1.f);float nd=t.first+(b+hist[cls][g])*(1+pres*(occ[cls][g]>0))+(noisy?fld[g]:0);
   if(seen[g]!=st||nd<dist[g]-1e-4){seen[g]=st;dist[g]=nd;par[g]=k;q.push({nd,g});}}}
 return 0;}
void commit(Route&r,int d){for(auto&s:r.seg)stamp(s.first,s.second,d);for(int v:r.via)stampV(v,d);}
bool isNoisy(const string&s){return s=="XTI"||s=="XTO"||s.substr(0,4)=="I2S_"||s=="DAC_SCLK"||s=="DAC_LRCK"||s=="DAC_SDIN"||s=="DAC_CLKOUT"||s=="SD_CLK"||s=="SD_CLK_MCU"||s=="OLED_SCK"||s=="OLED_MOSI";}
void field(){memset(fld,0,sizeof fld);auto put=[&](int k){int l=k/A,q=k%A,x=q%NX,y=q/NX;for(int j=-6;j<=6;j++)for(int i=-6;i<=6;i++){int a=x+i,b=y+j;if(a<0||b<0||a>=NX||b>=NY)continue;double d=hypot(i,j);if(d<6.5)fld[l*A+b*NX+a]=max(fld[l*A+b*NX+a],(float)(d<4.5?4:1.5));}};
 for(const char*n:{"FILT_P","FILT_N","HP_L","HP_R"}){int id=ni[n];for(int p:N[id].p)for(int k:PC[p])put(k);for(auto&g:RT[id].seg)put(g.first);}}
void routeNet(int n){noisy=isNoisy(N[n].n);if(noisy)field();Net&t=N[n];Route&r=RT[n];int id=n+1;commit(r,-1);r=Route();memset(nvv,0,sizeof nvv);
 if(t.p.empty())return; 
 // neck-down: power nets start at class1; fall back to class0
 auto add=[&](vector<int>&path,int cls){for(size_t i=0;i<path.size();i++){int k=path[i];if(i&&path[i]/A!=path[i-1]/A){r.via.push_back(k%A);nearv(k%A,1);}r.seg.push_back({k,cls});}r.path.push_back(path);r.pc.push_back(cls);};
 if(t.plane){for(int p:t.p){if(P[p].side==2)continue;vector<int>path;int c=t.cls;if(PC[p].empty()||!search(id,c,PC[p],true,path,0)){path.clear();c=0;if(!search(id,0,PC[p],true,path,0)){fails++;printf("noplane %s.%s\n",P[p].ref.c_str(),P[p].n.c_str());continue;}}
   // drop the in-plane last node; keep as via
   r.via.push_back(path[0]%A);nearv(path[0]%A,1);vector<int>q(path.begin()+1,path.end());for(int k:q)r.seg.push_back({k,c});r.path.push_back(q);r.pc.push_back(c);}
  commit(r,1);return;}
 vector<char>done(t.p.size(),0);vector<int>tree=PC[t.p[0]];done[0]=1;int left=t.p.size()-1;
 for(;left;left--){for(size_t i=0;i<t.p.size();i++)if(!done[i])for(int k:PC[t.p[i]])goal[k]=1;vector<int>path;int c=t.cls;int ok=search(id,c,tree,false,path,0);if(!ok&&c){path.clear();c=0;ok=search(id,0,tree,false,path,0);}
  for(size_t i=0;i<t.p.size();i++)if(!done[i])for(int k:PC[t.p[i]])goal[k]=0;
  if(!ok){fails++;printf("noroute %s\n",t.n.c_str());break;}
  int e=path[0];for(size_t i=0;i<t.p.size();i++)if(!done[i]){bool h=false;for(int k:PC[t.p[i]])if(k==e)h=true;if(h){done[i]=1;for(int k:PC[t.p[i]])tree.push_back(k);break;}}
  for(int k:path)tree.push_back(k);add(path,c);}
 commit(r,1);}
int main(int ac,char**av){allowIn2=ac>1?atoi(av[1]):0;int IT=ac>2?atoi(av[2]):60;if(ac>3)HI=atof(av[3]);FILE*f=fopen("geom.txt","r");char l[400],a[80],b[80],ref[80];
 while(fgets(l,400,f)){if(l[0]=='C')sscanf(l,"C %s",ref);else{Pad p;sscanf(l,"P %s %s %d %d %lf %lf %lf %lf",a,b,&p.side,&p.np,&p.x0,&p.y0,&p.x1,&p.y1);p.ref=ref;p.n=a;p.net=b;P.push_back(p);}}fclose(f);
 PC.resize(P.size());goal.assign(NV,0);
 for(size_t i=0;i<P.size();i++){auto&p=P[i];if(p.np)continue;if(!ni.count(p.net)){ni[p.net]=N.size();Net n;n.n=p.net;n.plane=p.net=="GND"?1:p.net=="3V3"?2:0;n.cls=(p.net=="SYS"||p.net=="VBUS"||p.net=="VBAT"||p.net=="1V8"||p.net=="SD_3V3"||p.net=="GND"||p.net=="3V3"||p.net=="SW_L1"||p.net=="SW_L2"||p.net=="HP_L"||p.net=="HP_R");N.push_back(n);}
  N[ni[p.net]].p.push_back(i);for(int k=0;k<NL;k++)if(p.side==2||(p.side==0&&k==0)||(p.side==1&&k==3))if(!(k==1&&!allowIn2))cellof(p,PC[i],k);}
 for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){double e=edge(i*S,j*S);for(int c=0;c<2;c++)for(int k=0;k<NL;k++)if(e<.2+HW[c]-.001)own[c][k*A+j*NX+i]=-1;if(e<.2+VR-.001)own[2][j*NX+i]=-1;}
 for(auto&p:P){int id=p.np?-1:ni[p.net]+1;for(int c=0;c<2;c++)for(int k=0;k<NL;k++)if(p.side==2||(p.side==0&&k==0)||(p.side==1&&k==3))mark(c,k,id,p,HW[c]+(p.np?HC:p.side==2?CL+.04:CL));
  mark(2,0,id,p,VR+(p.np?HC:p.side==2?CL+.04:CL)); bool ep=isep(p);bool vip=p.side!=2&&min(p.x1-p.x0,p.y1-p.y0)>=.39;if(!p.np&&!ep&&!vip)mark(2,0,-1,p,VR+.02);if(p.side==2&&!p.np)mark(2,0,-1,p,VR+.2);}
 for(size_t i=0;i+1<P.size();i++)if(P[i].ref.substr(0,2)=="NT"&&P[i+1].ref==P[i].ref){Pad z=P[i];z.x0=min(P[i].x0,P[i+1].x0);z.y0=min(P[i].y0,P[i+1].y0);z.x1=max(P[i].x1,P[i+1].x1);z.y1=max(P[i].y1,P[i+1].y1);mark(2,0,-1,z,VR+.12);Pad g=z;if(z.x1-z.x0>z.y1-z.y0){g.x0=min(P[i].x1,P[i+1].x1);g.x1=max(P[i].x0,P[i+1].x0);}else{g.y0=min(P[i].y1,P[i+1].y1);g.y1=max(P[i].y0,P[i+1].y0);}for(int c=0;c<2;c++)mark(c,P[i].side==1?3:0,-1,g,HW[c]+CL);}
 // prerouted EP vias
 f=fopen("epvias.txt","w");int gi=ni["GND"]+1;for(auto&p:P)if(p.net=="GND"&&isep(p)){double cx=(p.x0+p.x1)/2,cy=(p.y0+p.y1)/2;double sp=(p.x1-p.x0)*(p.y1-p.y0)>5?1.2:.55;int c=0;vector<pair<int,int>>v;
   for(double y=cy-1.6;y<=cy+1.6;y+=.1)for(double x=cx-1.6;x<=cx+1.6;x+=.1){int i=lround(x/S),j=lround(y/S);double X=i*S,Y=j*S;if(X-VR<p.x0||X+VR>p.x1||Y-VR<p.y0||Y+VR>p.y1)continue;if(own[2][j*NX+i]!=gi)continue;bool ok=true;for(auto&q:v)if(hypot(q.first-i,q.second-j)*S<sp)ok=false;if(!ok)continue;v.push_back({i,j});fprintf(f,"%.3f %.3f\n",X,Y);c++;}
   for(auto&q:v){Pad z;z.x0=z.x1=q.first*S;z.y0=z.y1=q.second*S;for(int c=0;c<2;c++)for(int k=0;k<NL;k++)mark(c,k,gi,z,VR+HW[c]+CL);mark(2,0,-1,z,2*VR+CL);}
   printf("EP %s %d vias\n",p.ref.c_str(),c);}fclose(f);
 for(int x=0;x<2;x++){for(int y=0;y<2;y++)TT[x][y]=disk(HW[x]+HW[y]+CL);TV[x]=disk(HW[x]+VR+CL);VT[x]=TV[x];}VV=disk(2*VR+CL);
 RT.resize(N.size());vector<int>ord;for(size_t i=0;i<N.size();i++)if(N[i].plane||N[i].p.size()>1)ord.push_back(i);
 auto ln=[&](int n){double x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(int p:N[n].p){x0=min(x0,P[p].x0);x1=max(x1,P[p].x1);y0=min(y0,P[p].y0);y1=max(y1,P[p].y1);}return x1-x0+y1-y0+(N[n].plane?100:0);};
 sort(ord.begin(),ord.end(),[&](int x,int y){return ln(x)<ln(y);});
 long best=1e9;vector<char>bad(N.size(),1);vector<Route>B;
 for(int it=0;it<IT;it++){fails=0;for(int n:ord)if(it<4||bad[n]||it%40==0)routeNet(n);
  // conflicts: own stamps removed
  long cf=0;map<string,int>who;vector<int>hk;for(int n:ord){Route&r=RT[n];commit(r,-1);int m=0;for(auto&s:r.seg)if(occ[s.second][s.first]>0){m++;int k=s.first,l=k/A,q=k%A;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){int x=q%NX+i,y=q/NX+j;if(x<0||y<0||x>=NX||y>=NY)continue;for(int c=0;c<2;c++)hist[c][l*A+y*NX+x]+=HI*(abs(i)+abs(j)<2?1:.5);}}for(int v:r.via)if(occ[2][v]>0){m++;for(int j=-3;j<=3;j++)for(int i=-3;i<=3;i++){int x=v%NX+i,y=v/NX+j;if(x<0||y<0||x>=NX||y>=NY)continue;hist[2][y*NX+x]+=HI*4;}}commit(r,1);bad[n]=m>0;if(m){cf+=m;who[N[n].n]=m;}}
  if(cf+fails*50<best){best=cf+fails*50;B=RT;}
  if(it%25==0||cf==0){printf("it %d conflicts %ld nets %zu fails %ld\n",it,cf,who.size(),fails);fflush(stdout);}
  if(cf==0)break;pres=min(pres*1.12f,40.f);
  if(it==IT-1){map<pair<int,int>,int>hs;for(int n:ord){commit(RT[n],-1);for(auto&s:RT[n].seg)if(occ[s.second][s.first]>0){int q=s.first%A;hs[{q%NX/20,q/NX/20}]++;}commit(RT[n],1);}for(auto&h:hs)if(h.second>8)printf("hot x%d y%d : %d\n",h.first.first*2,h.first.second*2,h.second);for(auto&w:who)printf("%s:%d ",w.first.c_str(),w.second);puts("");}}
 RT=B;f=fopen("routes.txt","w");for(int n:ord){Route&r=RT[n];for(int v:r.via)fprintf(f,"V %s %.3f %.3f\n",N[n].n.c_str(),v%A%NX*S,v%A/NX*S);
  for(size_t q=0;q<r.path.size();q++){auto&p=r.path[q];double w=2*HW[r.pc[q]];size_t i=0;while(i+1<p.size()){if(p[i]/A!=p[i+1]/A){i++;continue;}int d=p[i+1]-p[i];size_t j=i+1;while(j+1<p.size()&&p[j+1]-p[j]==d&&p[j+1]/A==p[i]/A)j++;fprintf(f,"T %s %d %.2f %.3f %.3f %.3f %.3f\n",N[n].n.c_str(),p[i]/A,w,p[i]%A%NX*S,p[i]%A/NX*S,p[j]%A%NX*S,p[j]%A/NX*S);i=j;}}}
 fclose(f);printf("best %ld\n",best);}
