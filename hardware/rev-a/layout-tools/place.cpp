#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <map>
#include <algorithm>
using namespace std;
struct Pad{string n,net;int side,np;double x0,y0,x1,y1;};
struct R{double x0,y0,x1,y1;};
struct Comp{string r;int fix,side;R c;vector<Pad>p;double x=0,y=0;int rot=0;bool big;};
vector<Comp> C; map<string,int> ix; vector<R> obs[2];
unsigned long long s=88172645463325252ull; double rnd(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>11)*(1.0/9007199254740992.0);}
R tf(const Comp&c,const R&r){ if(c.fix)return r; double a[4]={r.x0,r.y0,r.x1,r.y1}; 
 // KiCad flip mirrors, then rot. mirror x for back
 if(c.side){double t=-a[0];a[0]=-a[2];a[2]=t;}
 for(int k=0;k<c.rot;k++){double x0=-a[3],x1=-a[1],y0=a[0],y1=a[2];a[0]=x0;a[1]=y0;a[2]=x1;a[3]=y1;}
 return {a[0]+c.x,a[1]+c.y,a[2]+c.x,a[3]+c.y};}
double ov(const R&a,const R&b){double w=min(a.x1,b.x1)-max(a.x0,b.x0),h=min(a.y1,b.y1)-max(a.y0,b.y0);return w>0&&h>0?w*h+.3*min(w,h):0;}
struct PR{int c,p;}; struct Net{vector<PR>v;double w;}; vector<Net>N; vector<vector<int>>cn; 
struct Nr{int c;int p;int c2;int p2;double w;}; vector<Nr>NR; vector<vector<int>>cr;
void pc(int c,int p,double&x,double&y){R r=tf(C[c],{C[c].p[p].x0,C[c].p[p].y0,C[c].p[p].x1,C[c].p[p].y1});x=(r.x0+r.x1)/2;y=(r.y0+r.y1)/2;}
double nc(const Net&n){double a=1e9,b=-1e9,c=1e9,d=-1e9;for(auto&q:n.v){double x,y;pc(q.c,q.p,x,y);a=min(a,x);b=max(b,x);c=min(c,y);d=max(d,y);}return n.w*(b-a+d-c);}
double nr(const Nr&q){double x,y,u,v;pc(q.c,q.p,x,y);pc(q.c2,q.p2,u,v);double d=fabs(x-u)+fabs(y-v);bool xs=C[q.c].side!=C[q.c2].side&&C[q.c2].p[q.p2].side!=2;return q.w*(d+(xs?1.2:0));}
double G=.25,ow=5;
R cy(int i){R r=tf(C[i],C[i].c);return {r.x0-G,r.y0-G,r.x1+G,r.y1+G};}
double oc(int i){R r=cy(i);double o=0;auto&c=C[i];
 for(auto&q:obs[c.side])o+=ov(r,q);
 for(size_t j=0;j<C.size();j++)if((int)j!=i&&!C[j].fix&&C[j].side==c.side){R t=tf(C[j],C[j].c);t.x0-=.0;o+=ov(r,t);}
 double e=.3;o+=5*(max(0.,e-r.x0)+max(0.,e-r.y0)+max(0.,r.x1-32.45+e)+max(0.,r.y1-27+e));
 return o;}
double cc(int i){double t=ow*oc(i);for(int k:cn[i])t+=nc(N[k]);for(int k:cr[i])t+=nr(NR[k]);
 return t;}
int main(int ac,char**av){ if(ac>1)s+=atoi(av[1])*7919ull; FILE*f=fopen("geom.txt","r");char l[400],a[60],b[60];
 while(fgets(l,400,f)){ if(l[0]=='C'){Comp c;int k;sscanf(l,"C %s %d %d %lf %lf %lf %lf %d",a,&c.fix,&c.side,&c.c.x0,&c.c.y0,&c.c.x1,&c.c.y1,&k);c.r=a;ix[a]=C.size();C.push_back(c);} else{Pad p;sscanf(l,"P %s %s %d %d %lf %lf %lf %lf",a,b,&p.side,&p.np,&p.x0,&p.y0,&p.x1,&p.y1);p.n=a;p.net=b;C.back().p.push_back(p);} } fclose(f);
 for(auto&c:C){ if(c.r[0]=='N'){c.c={9,9,-9,-9};for(auto&p:c.p){c.c.x0=min(c.c.x0,p.x0-.15);c.c.y0=min(c.c.y0,p.y0-.15);c.c.x1=max(c.c.x1,p.x1+.15);c.c.y1=max(c.c.y1,p.y1+.15);}}
  if(!c.fix){c.x=4+rnd()*24;c.y=3+rnd()*20;c.side=rnd()<.9;c.rot=rnd()*4;} }
 for(auto&c:C)if(c.fix){obs[c.side].push_back(c.c);for(auto&p:c.p){double m=.25;R q={p.x0-m,p.y0-m,p.x1+m,p.y1+m};if(p.side==2){obs[0].push_back(q);obs[1].push_back(q);}else obs[p.side].push_back(q);}}
 obs[0].push_back({0,0,1.55,9.35});obs[1].push_back({0,0,1.55,9.35});
 obs[1].push_back({18.6,21.5,21.4,24.3});obs[1].push_back({25.7,21.2,28.2,23.8}); // EP vias
 map<string,Net>m;for(size_t i=0;i<C.size();i++)for(size_t p=0;p<C[i].p.size();p++){string n=C[i].p[p].net;if(n=="-"||n[0]=='N'&&n[1]=='C'&&n[2]=='_'||n=="GND"||n=="3V3")continue;m[n].v.push_back({(int)i,(int)p});}
 cn.resize(C.size());cr.resize(C.size());
 for(auto&q:m){auto n=q.second;string k=q.first;n.w=1;if(k=="1V8"||k=="SYS"||k=="SD_3V3")n.w=.5;if(k[0]=='F'||k=="VA_N"||k[0]=='X')n.w=1.5;if(k.substr(0,2)=="HP")n.w=2;if(k=="VBUS"||k=="VBAT")n.w=1.2;if(n.v.size()<2)continue;int id=N.size();N.push_back(n);vector<int>u;for(auto&x:n.v)u.push_back(x.c);sort(u.begin(),u.end());u.erase(unique(u.begin(),u.end()),u.end());for(int x:u)cn[x].push_back(id);}
 f=fopen("near.txt","r");char c[60],d[60];double w;while(fscanf(f,"%s %s %s %s %lf",a,b,c,d,&w)==5){Nr q;q.c=ix[a];q.c2=ix[c];q.p=q.p2=-1;for(size_t i=0;i<C[q.c].p.size();i++)if(C[q.c].p[i].n==b)q.p=i;for(size_t i=0;i<C[q.c2].p.size();i++)if(C[q.c2].p[i].n==d)q.p2=i;if(q.p<0||q.p2<0){printf("bad %s %s %s %s\n",a,b,c,d);return 1;}q.w=w;NR.push_back(q);cr[q.c].push_back(NR.size()-1);cr[q.c2].push_back(NR.size()-1);}
 vector<int>mv;for(size_t i=0;i<C.size();i++)if(!C[i].fix)mv.push_back(i);
 // GPIO swap pool on U1
 int U=ix["U1"];vector<int>pool;map<int,pair<int,int>>loc;bool adc[80]={0};for(size_t i=0;i<C[U].p.size();i++){int n=atoi(C[U].p[i].n.c_str());static const int ok[]={6,7,9,10,11,12,13,14,15,16,17,18,19,21,22,23,24,27,36,37,43,44,45,47,48,50};for(int o:ok)if(o==n){for(size_t k=0;k<N.size();k++)for(size_t v=0;v<N[k].v.size();v++)if(N[k].v[v].c==U&&N[k].v[v].p==(int)i){loc[i]={(int)k,(int)v};pool.push_back(i);}adc[i]=(n==6||n==7||(n>=9&&n<=15));}}
 long NI=ac>2?atol(av[2]):12000000;double T0=30,T1=.02;
 for(long it=0;it<NI;it++){double fr=(double)it/NI,T=T0*pow(T1/T0,fr);ow=4+400*fr*fr*fr;double R0=12*pow(1-fr,1.5)+.15;int i=mv[(int)(rnd()*mv.size())];double z=rnd();
  if(z<.02){int p=pool[(int)(rnd()*pool.size())],q=pool[(int)(rnd()*pool.size())];if(p==q)continue;auto&A=loc[p];auto&B=loc[q];
   if((C[U].p[p].net=="BAT_SENSE"&&!adc[q])||(C[U].p[q].net=="BAT_SENSE"&&!adc[p]))continue;
   double o=nc(N[A.first])+nc(N[B.first]);N[A.first].v[A.second].p=q;N[B.first].v[B.second].p=p;double n=nc(N[A.first])+nc(N[B.first]);
   if(n>o&&rnd()>=exp((o-n)/T)){N[A.first].v[A.second].p=p;N[B.first].v[B.second].p=q;}else{swap(A,B);swap(C[U].p[p].net,C[U].p[q].net);}continue;}
  if(z<.08){int j=mv[(int)(rnd()*mv.size())];if(i==j)continue;double o=cc(i)+cc(j);auto A=C[i],B=C[j];swap(C[i].x,C[j].x);swap(C[i].y,C[j].y);swap(C[i].side,C[j].side);double n=cc(i)+cc(j);if(n>o&&rnd()>=exp((o-n)/T)){C[i].x=A.x;C[i].y=A.y;C[i].side=A.side;C[j].x=B.x;C[j].y=B.y;C[j].side=B.side;}continue;}
  double o=cc(i);auto&q=C[i];double x=q.x,y=q.y;int r=q.rot,sd=q.side;
  if(z<.18)q.rot=rnd()*4;else if(z<.23&&q.r[0]!='T'&&q.r!="J5")q.side^=1;else if(z<.27){q.x=1+rnd()*30;q.y=1+rnd()*25;}else{q.x+=(rnd()*2-1)*R0;q.y+=(rnd()*2-1)*R0;}
  q.x=round(q.x*20)/20;q.y=round(q.y*20)/20;if((q.r[0]=='T'||q.r=="J5"))q.side=1;
  double n=cc(i);if(n>o&&rnd()>=exp((o-n)/T)){q.x=x;q.y=y;q.rot=r;q.side=sd;}}
 double to=0,tn=0;for(int i:mv){double o=oc(i);if(o>.001)printf("overlap %s %.3f\n",C[i].r.c_str(),o);to+=o;}for(auto&n:N)tn+=nc(n)/n.w;double q=0;for(auto&n:NR)q+=nr(n);
 printf("overlap %.3f wire %.1f near %.1f\n",to,tn,q);
 char fn[40];sprintf(fn,"pos%s.txt",ac>1?av[1]:"0");f=fopen(fn,"w");for(int i:mv)fprintf(f,"%s %.3f %.3f %d %d\n",C[i].r.c_str(),C[i].x,C[i].y,C[i].rot*90,C[i].side);for(int p:pool)fprintf(f,"@%s %s\n",C[U].p[p].n.c_str(),C[U].p[p].net.c_str());fclose(f);}
