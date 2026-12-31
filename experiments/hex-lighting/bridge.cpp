// Build original meshes and camera once per requested phase, without modifying the episode.
#define main episode_main
#include "stage.cpp"
#undef main
#include <cstdint>
int main(int argc,char**argv){
 if(argc!=3)return 1;
 auto cam=stage(atoi(argv[1])/24.f);
 static_assert(sizeof(Camera)==28 && sizeof(V)==12 && sizeof(Mat)==24 && sizeof(Face)==12);
 auto out=fopen(argv[2],"wb"); if(!out)return 2;
 uint32_t sizes[]={(uint32_t)p.size(),(uint32_t)faces.size()};
 fwrite(sizes,4,2,out);fwrite(&cam,28,1,out);
 fwrite(p.data(),12,p.size(),out);fwrite(n.data(),12,n.size(),out);
 fwrite(faces.data(),12,faces.size(),out);fwrite(m.data(),24,m.size(),out);
 return fclose(out);
}
