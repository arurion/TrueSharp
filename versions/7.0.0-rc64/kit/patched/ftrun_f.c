#include <stdio.h>
#include <stdlib.h>
#include <ft2build.h>
#include FT_FREETYPE_H
#include FT_MODULE_H
/* usage: ftrun font ppem interp(35|40) loadflags(hex) gid [gid...]
   prints: gid err npts then x y per point */
int main(int argc,char**argv){
  FT_Library lib; FT_Face face;
  if(argc<6){fprintf(stderr,"usage\n");return 2;}
  FT_Init_FreeType(&lib);
  FT_UInt ver=(FT_UInt)atoi(argv[3]);
  FT_Property_Set(lib,"truetype","interpreter-version",&ver);
  int e=FT_New_Face(lib,argv[1],0,&face);
  if(e){printf("newface err=%d\n",e);return 1;}
  e=FT_Set_Pixel_Sizes(face,0,(FT_UInt)atoi(argv[2]));
  if(e){printf("setsize err=%d\n",e);return 1;}
  long flags=strtol(argv[4],0,16);
  for(int a=5;a<argc;a++){
    int gid=atoi(argv[a]);
    e=FT_Load_Glyph(face,gid,(FT_Int32)flags);
    printf("gid=%d err=%d",gid,e);
    if(!e && face->glyph->format==FT_GLYPH_FORMAT_OUTLINE){
      FT_Outline*o=&face->glyph->outline;
      printf(" npts=%d",o->n_points);
      for(int i=0;i<o->n_points;i++) printf(" %ld,%ld",(long)o->points[i].x,(long)o->points[i].y);
    }
    printf("\n"); fflush(stdout);
  }
  return 0;
}
