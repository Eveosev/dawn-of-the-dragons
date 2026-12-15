#include <algorithm>
#include <cmath>
#include <vector>
#include <stdio.h>
#include <stdlib.h>
#include <thread>
#include <atomic>
#include <chrono>
using namespace std;
struct V {
 float x,y,z;
 V operator+(V a) const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a) const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(float s) const{return {x*s,y*s,z*s};}
 V operator*(V a) const{return {x*a.x,y*a.y,z*a.z};}
 float operator[](int i)const{return (&x)[i];}
 V cross(V a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
 float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V unit()const{return *this*(1.f/sqrtf(max(1.e-25f,dot(*this))));}
};
struct Ray {V o,d,rec;};
struct Box {
 V l{1e7f,1e7f,1e7f},r{-1e7f,-1e7f,-1e7f};
 void add(V a){
  l={min(l.x,a.x),min(l.y,a.y),min(l.z,a.z)};r={max(r.x,a.x),max(r.y,a.y),max(r.z,a.z)};
 }
 bool hit(const Ray &r0,float mx)const{
  const V a=(l-r0.o)*r0.rec,b=(r-r0.o)*r0.rec;
  float x=max(max(min(a.x,b.x),min(a.y,b.y)),max(0.f,min(a.z,b.z)));
  float y=min(min(max(a.x,b.x),max(a.y,b.y)),min(mx,max(a.z,b.z)));
  return x<=y;
 }
};
struct Tri {
 V a,u,v,centroid;
 bool hit(const Ray &s,float &dist)const{
  V p=s.d.cross(v);
  float d=u.dot(p);
  if(fabsf(d)<1e-11f)return false;
  float k=1.f/d;
  V t=s.o-a;
  float s1=t.dot(p)*k;
  if(s1<0||s1>1)return false;
  V q=t.cross(u);
  float t1=s.d.dot(q)*k;
  if(t1<0||t1+s1>1)return false;
  float t2=v.dot(q)*k;
  if(t2<.0011f||t2>dist)return false;
  dist=t2;
  return true;
 }
};
struct Node{
 Box b;int start=0,stop=0,left=-1,right=-1,plane=0;
};
vector<Node>tree;
vector<Tri>tris;
int partition(int a,int b){
 int j=tree.size();
 Node q;q.start=a;q.stop=b;Box center;
 for(int i=a;i<b;i++){auto &t=tris[i];q.b.add(t.a);q.b.add(t.a+t.u);q.b.add(t.a+t.v);center.add(t.centroid);}
 tree.push_back(q);
 if(b-a>6){
  V ext=center.r-center.l;
  int d=(ext.x>ext.y&&ext.x>ext.z)?0:(ext.y>ext.z?1:2);
  int m=(a+b)/2;
  nth_element(tris.begin()+a,tris.begin()+m,tris.begin()+b,[d](auto&x,auto&y){return x.centroid[d]<y.centroid[d];});
  int l=partition(a,m),r=partition(m,b);
  tree[j].left=l;tree[j].right=r;tree[j].plane=d;
 }
 return j;
}
void trace(int j,const Ray&ray,float &dist){
 auto &n=tree[j];if(!n.b.hit(ray,dist))return;
 if(n.left<0){for(int i=n.start;i<n.stop;i++)tris[i].hit(ray,dist);return;}
 if(ray.d[n.plane]<0){trace(n.right,ray,dist);trace(n.left,ray,dist);}
 else {trace(n.left,ray,dist);trace(n.right,ray,dist);}
}
struct Data{V x,n;};
int main(int argc,char**argv){
 setbuf(stdout,nullptr);
 int n,m,nsamp;
 if(fread(&n,4,1,stdin)!=1||fread(&m,4,1,stdin)!=1||fread(&nsamp,4,1,stdin)!=1)return 1;
 vector<Data>v(n);vector<int>f(m*3);
 if(fread(v.data(),sizeof(Data),n,stdin)!=n||fread(f.data(),sizeof(int),3*m,stdin)!=3*m)return 1;
 for(int i=0;i<3*m;i+=3){
  V a=v[f[i]].x,b=v[f[i+1]].x,c=v[f[i+2]].x;V no=(b-a).cross(c-a);
  if(no.dot(no)>1.e-19f)tris.push_back({a,b-a,c-a,(a+b+c)*(1.f/3)});
 }
 tree.reserve(m);partition(0,tris.size());
 vector<float> output(n);vector<V> directions;
 for(int j=0;j<nsamp;j++){
  float t=(j+.5f)/nsamp,a=j*2.3999632f;
  directions.push_back({sqrtf(t)*cosf(a),sqrtf(t)*sinf(a),sqrtf(1-t)});
 }
 atomic<int> offs(0);
 auto worker=[&](){
  for(;;){
   int st=offs.fetch_add(48);
   if(st>=n)return;
   for(int k=st;k<min(st+48,n);k++){
    V p=v[k].x,N=v[k].n.unit();
    V a=(fabsf(N.z)<.875f?V{0,0,1}:V{1,0,0}).cross(N).unit();
    V b=N.cross(a);
    float occ=0;
    for(V l:directions){
     V d=(a*l.x+b*l.y+N*l.z).unit();
     Ray ray{p+N*.0027f,d,{1.f/(d.x+1e-19f),1.f/(d.y+1e-19f),1.f/(d.z+1e-19f)}};
     float dist=.72f;
     trace(0,ray,dist);
     if(dist<.72f)occ+=(1.f-dist/.72f)/(1.f+.826f*dist/.28f);
    }
    output[k]=occ/nsamp;
   }
  }
 };
 vector<thread> pool;
 for(int i=0;i<min(9u,max(2u,thread::hardware_concurrency()-2));i++)pool.emplace_back(worker);
 for(auto &w:pool)w.join();
 fwrite(output.data(),sizeof(float),n,stdout);
}
