// Optional CPU ambient occlusion for the lightweight browser mesh. Blender
// renders the unbaked master. A separate BVH is built for each movable part.
#include <array>
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <numeric>
#include <thread>
#include <vector>
using namespace std;
struct V {
 float x,y,z;
 V operator+(V p)const{return {x+p.x,y+p.y,z+p.z};}
 V operator-(V p)const{return {x-p.x,y-p.y,z-p.z};}
 V operator*(float s)const{return {x*s,y*s,z*s};}
 float operator[](int i)const{return i==0?x:i==1?y:z;}
};
static V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V unit(V a){return a*(1.f/sqrtf(max(1e-12f,dot(a,a))));}
struct Bounds {
 V a={1e5f,1e5f,1e5f},b={-1e5f,-1e5f,-1e5f};
 void add(V p){
  a={min(a.x,p.x),min(a.y,p.y),min(a.z,p.z)};
  b={max(b.x,p.x),max(b.y,p.y),max(b.z,p.z)};
 }
 bool hit(V o,V inv,float mx) const {
  float t=0;
  for(int k=0;k<3;++k){
   float near=(a[k]-o[k])*inv[k],far=(b[k]-o[k])*inv[k];
   if(near>far)swap(near,far);
   mx=min(mx,far);t=max(t,near);
  }
  return t<=mx;
 }
};
struct Tri {
 V a,b,c,mid;
 Tri(V u,V v,V w):a(u),b(v),c(w),mid((u+v+w)*(1.f/3)){}
 float hit(V o,V d,float limit)const{
  V e1=b-a,e2=c-a,h=cross(d,e2);
  float det=dot(e1,h);
  if(fabsf(det)<1e-10f)return limit;
  float f=1/det;
  V oa=o-a;float u=dot(oa,h)*f;
  if(u<0||u>1)return limit;
  V q=cross(oa,e1);
  float v=dot(d,q)*f;
  if(v<0||u+v>1)return limit;
  float t=dot(e2,q)*f;
  return t>.00041f?min(t,limit):limit;
 }
};
struct Node { Bounds box; int lo=0,hi=0,right=0,axis=0; };
struct Scene {
 vector<Tri> tr;vector<Node> tree;
 int build(int lo,int hi){
  int id=tree.size();tree.emplace_back();Bounds centers,box;
  for(int i=lo;i<hi;++i){auto &t=tr[i];box.add(t.a);box.add(t.b);box.add(t.c);centers.add(t.mid);}
  tree[id].box=box;
  if(hi-lo<=7){tree[id].lo=lo;tree[id].hi=hi;return id;}
  V extent=centers.b-centers.a;int axis=extent.x<extent.y?1:0;if(extent[axis]<extent.z)axis=2;
  int mid=(lo+hi)/2;
  nth_element(tr.begin()+lo,tr.begin()+mid,tr.begin()+hi,[axis](const Tri &a,const Tri &b){return a.mid[axis]<b.mid[axis];});
  tree[id].axis=axis;build(lo,mid);int next=build(mid,hi);tree[id].right=next;
  return id;
 }
 float trace(V o,V d,V inv,float mx,int j=0)const{
  auto &p=tree[j];if(!p.box.hit(o,inv,mx))return mx;
  if(p.right){
   int a=j+1,b=p.right;if(d[p.axis]<0)swap(a,b);
   mx=trace(o,d,inv,mx,a);if(mx<.00092f)return mx;
   return trace(o,d,inv,mx,b);
  }
  for(int k=p.lo;k<p.hi;k++)mx=tr[k].hit(o,d,mx);
  return mx;
 }
};
extern "C" void bake(int n,const V* points,const V* normals,int nf,const int* faces,int rays,float distance,int threads,uint8_t* out){
 Scene s;s.tr.reserve(nf);s.tree.reserve(nf/2);
 for(int i=0;i<nf;i++)s.tr.emplace_back(points[faces[3*i]],points[faces[3*i+1]],points[faces[3*i+2]]);
 s.build(0,nf);
 vector<V> samples(rays);
 for(int i=0;i<rays;i++){
  float r=(i+.521f)/rays,a=i*2.39996323f;
  samples[i]={sqrtf(r)*cosf(a),sqrtf(r)*sinf(a),sqrtf(1-r)};
 }
 atomic<int> cursor{0};
 auto worker=[&](){
  for(;;){
   int start=cursor.fetch_add(192);if(start>=n)break;
   for(int j=start;j<min(start+192,n);j++){
    V z=unit(normals[j]),x=unit(cross(z,fabsf(z.z)<.876f?V{0,0,1}:V{0,1,0})),y=cross(z,x);
    V o=points[j]+z*.00162f;float occ=0;
    for(V v:samples){
     V d=x*v.x+y*v.y+z*v.z;
     V inv={1/(d.x+1e-14f),1/(d.y+1e-14f),1/(d.z+1e-14f)};
     float t=s.trace(o,d,inv,distance);
     float k=1-t/distance;
     occ+=k*k;
    }
    float f=1.f-occ/rays;
    out[j]=uint8_t(255*max(.09f,powf(f,1.83f))+.5f);
   }
  }
 };
 vector<thread> workers;
 for(int j=0;j<threads;j++)workers.emplace_back(worker);
 for(auto&thread:workers)thread.join();
}
