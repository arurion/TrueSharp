#include <stdio.h>
#include <stdlib.h>
#include <ft2build.h>
#include FT_FREETYPE_H
/* usage: ftcmap font platform encoding  (reads codepoints from stdin) -> prints "cp gid" */
int main(int argc,char**argv){
  FT_Library lib; FT_Face face;
  FT_Init_FreeType(&lib);
  if(FT_New_Face(lib,argv[1],0,&face)){printf("newface-fail\n");return 1;}
  int pl=atoi(argv[2]),en=atoi(argv[3]); int found=0;
  for(int i=0;i<face->num_charmaps;i++){
    if(face->charmaps[i]->platform_id==pl && face->charmaps[i]->encoding_id==en){FT_Set_Charmap(face,face->charmaps[i]);found=1;}
  }
  if(!found){printf("nocharmap %d\n",face->num_charmaps);return 2;}
  unsigned long cp;
  while(scanf("%lu",&cp)==1) printf("%lu %u\n",cp,FT_Get_Char_Index(face,cp));
  return 0;
}
