/* Lines draw lots, followed in time. A block: T lines, each joined by a film (drop VH, resistance RON) to one clock node (CB, fed through RF).
Lines float, pull their neighbours by g, lose charge into their cells above REST, and are drawn slowly (time TAU) to -W by one leaky film over all lines: so they make themselves ready.
A beat: the node rises by SLOPE; when it falls, a line has fired, and the feed goes to the reading level V+VH 1 ns later; then the line is read; then the node goes to BASE and waits GAP.
A long read is not run through: chance of firing and leaking are raised by READ/HOLD. Beats go on until every living line has given its name, at most MORE x T.
A film fires by chance: rate = ln2/100 ns * exp((|V|-V0)/width). Steps 0.05 ns while a film is on, 0.25 ns while all are off.
usage: lots_t key=value ... -> one line of JSON */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
enum{MX=16};
static uint64_t x_=88172645463325252ULL; static double U01(void){x_^=x_<<13;x_^=x_>>7;x_^=x_<<17;return (x_>>11)*(1.0/9007199254740992.0);}
static double G01(void){double a=U01();if(a<1e-300)a=1e-300;return sqrt(-2*log(a))*cos(6.283185307179586*U01());}
static double V0=3,WID=.04,SIG=.03,GC=.25,V=1,W=1.2,SL=.01,VH=.5,RON=1,C=.2,CB=.05,RF=3,LOAD=.05,REST=.3,READ=700,HOLD=20,DEAD=.05,TAU=5000,BASE=0,GAP=30,MORE=4; static int T=4,N=256;
static double Q[MX][MX],v0[MX],v[MX],b,L0; static int on[MX],dead[MX]; static double wid;
static int step(double src,double mul,double *used){ /* returns a bit mask of lines that fired upwards */
  int any=0,m=0; for(int j=0;j<T;j++)any|=on[j]; double dt=any?.05:.25; *used=dt; double cur[MX]; int fresh[MX]={0};
  for(int j=0;j<T;j++){ double d=b-v[j]; if(!on[j]&&!dead[j]){ double z=(fabs(d)-v0[j])/wid; if(z>-40){ double l=L0*exp(z>20?20:z); if(l>20)l=20; if(U01()<1-exp(-l*dt*mul)){on[j]=d>0?1:-1;fresh[j]=1;if(d>0)m|=1<<j;} } } }
  double g=1/RF,s=src/RF;
  for(int j=0;j<T;j++){ double i=0; if(on[j]){ i=(b-v[j]-on[j]*VH)/RON; if(!fresh[j]&&i*on[j]<=1e-4){on[j]=0;i=0;} } if(on[j]){g+=1/RON;s+=(v[j]+on[j]*VH)/RON;} cur[j]=i-(v[j]>REST?LOAD*(v[j]-REST):0)-(v[j]+W)*C*mul/TAU; }
  for(int j=0;j<T;j++){double a=0;for(int k=0;k<T;k++)a+=Q[j][k]*cur[k];v[j]+=dt*a;}
  b=s/g+(b-s/g)*exp(-dt*g/CB); return m; }
static void inv(void){ double a[MX][2*MX]; memset(a,0,sizeof a); for(int i=0;i<T;i++){a[i][i]=C;if(i)a[i][i-1]=-GC*C;if(i<T-1)a[i][i+1]=-GC*C;a[i][T+i]=1;}
  for(int i=0;i<T;i++){double p=a[i][i];for(int k=0;k<2*T;k++)a[i][k]/=p;for(int r=0;r<T;r++)if(r!=i){double f=a[r][i];for(int k=0;k<2*T;k++)a[r][k]-=f*a[i][k];}} for(int i=0;i<T;i++)for(int k=0;k<T;k++)Q[i][k]=a[i][T+k]; }
int main(int n_,char**a){ int seed=1; for(int i=1;i<n_;i++){ char*e=strchr(a[i],'='); if(!e)return 2; *e=0; double z=atof(e+1); struct{const char*n;double*p;}d[]={{"v0",&V0},{"wid",&WID},{"sig",&SIG},{"g",&GC},{"v",&V},{"w",&W},{"slope",&SL},{"vh",&VH},{"ron",&RON},{"c",&C},{"cb",&CB},{"rf",&RF},{"load",&LOAD},{"rest",&REST},{"read",&READ},{"hold",&HOLD},{"dead",&DEAD},{"tau",&TAU},{"base",&BASE},{"gap",&GAP},{"more",&MORE}}; int ok=0; for(unsigned q=0;q<sizeof d/sizeof*d;q++)if(!strcmp(a[i],d[q].n)){*d[q].p=z;ok=1;} if(!strcmp(a[i],"T"))T=z,ok=1; if(!strcmp(a[i],"blocks"))N=z,ok=1; if(!strcmp(a[i],"seed"))seed=z,ok=1; if(!ok){fprintf(stderr,"? %s\n",a[i]);return 2;} }
  x_^=(uint64_t)seed*0x9E3779B97F4A7C15ULL; for(int i=0;i<50;i++)U01(); L0=log(2)/100; wid=WID*V0; inv(); double UP=V+VH,top=V0+.2,u; long alive=0,good=0,first=0,beats=0,two=0,late=0,again=0,ends=0,none=0; double time=0;
  for(int bl=0;bl<N;bl++){ int got=0,at=0,all=(1<<T)-1,dm=0; for(int j=0;j<T;j++){v0[j]=V0+SIG*G01();dead[j]=U01()<DEAD;if(dead[j])dm|=1<<j;else alive++;} got=dm;
    for(int j=0;j<T;j++){v[j]=-W;on[j]=0;} b=BASE; double t;
    for(int q=0;q<MORE*T&&got!=all;q++){ int hit=0,more=0; double lev=V0-W-12*wid-4*SIG,seen=1e9; if(lev<BASE)lev=BASE; t=0; beats++;
      while(lev<top){ double s=t>seen+1?UP:lev; int m=step(s,1,&u); t+=u; lev+=SL*u; if(m){hit|=m;if(seen>1e8)seen=t;} if(t>seen+5)break; } time+=t;
      int quiet=!hit; for(t=0;t<(quiet?0:HOLD);){more|=step(UP,t<8?1:READ/(HOLD-8),&u);t+=u;}
      int s=hit|more,c=__builtin_popcount(s); if(c>1){two++;if(__builtin_popcount(hit)==1)late++;} if(!c)none++;
      if(c==1){ if(s&got)again++; else got|=s; } for(t=0;t<GAP;){step(BASE,1,&u);t+=u;} time+=GAP; if(q<T)at=got; }
    first+=__builtin_popcount(at&~dm);
    good+=__builtin_popcount(got&~dm); ends+=got==all; }
  double A=alive?alive:1,B_=beats?beats:1; printf("{\"lines\": %.4f, \"first\": %.4f, \"end\": %.4f, \"beats\": %.3f, \"two\": %.4f, \"late\": %.4f, \"again\": %.4f, \"none\": %.4f, \"ns\": %.1f}\n",good/A,first/A,(double)ends/N,beats/A,two/B_,late/B_,again/B_,none/B_,time/A); return 0; }
