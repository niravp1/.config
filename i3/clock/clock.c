#include <X11/extensions/shape.h>
#include <X11/Xft/Xft.h>
#include <X11/extensions/Xfixes.h>
#include <X11/Xatom.h>
#include <time.h>
#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define W 53
#define H 19
int main(void){
 Display*d=XOpenDisplay(NULL);if(!d)return 1;
 int s=DefaultScreen(d); Window root=RootWindow(d,s);
 XVisualInfo vi;if(!XMatchVisualInfo(d,s,32,TrueColor,&vi))return 2;
 Colormap cm=XCreateColormap(d,root,vi.visual,AllocNone);
 XSetWindowAttributes a={.override_redirect=True,.colormap=cm,.background_pixel=0,.border_pixel=0,.event_mask=ExposureMask};
 int x=DisplayWidth(d,s)-W-1,y=DisplayHeight(d,s)-H-1;
 Window w=XCreateWindow(d,root,x,y,W,H,0,32,InputOutput,vi.visual,CWColormap|CWBorderPixel|CWBackPixel|CWOverrideRedirect|CWEventMask,&a);
 XStoreName(d,w,"Adaptive clock"); XClassHint cls={"clock","Polybar"};XSetClassHint(d,w,&cls);
 XserverRegion empty=XFixesCreateRegion(d,NULL,0);XFixesSetWindowShapeRegion(d,w,ShapeInput,0,0,empty);
 XftFont*f=XftFontOpenName(d,s,":family=EVA-Matisse_Classic:style=EB:pixelsize=13");if(!f)return 3;
 Pixmap p=XCreatePixmap(d,w,W,H,32);GC gc=XCreateGC(d,p,0,NULL);
 XftDraw*draw=XftDrawCreate(d,p,vi.visual,cm);
 XRenderColor clear={0,0,0,0};
 int white=1,alpha=0,last=-1,old=-1,tick=0; char buf[8],prev[8]="";
 unsigned char skip[H][W]={0};
 XMapRaised(d,w);
 for(;;){
  while(XPending(d)){XEvent e;XNextEvent(d,&e);last=-1;}
  Window r,c;int mx,my,dx,dy;unsigned mask;
  XQueryPointer(d,root,&r,&c,&mx,&my,&dx,&dy,&mask);
  int near=mx>=x-12 && my>=y-12;
  if(near){if(alpha>0)alpha--;}else if(alpha<4)alpha++;
  time_t now=time(NULL);strftime(buf,sizeof buf,"%H:%M",localtime(&now));
  if((tick++%3==0||last<0||alpha==1)&&!near){
   XImage*im=XGetImage(d,root,x,y,W,H,AllPlanes,ZPixmap);
   if(im){long total=0,n=0;
    for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(!skip[j][i]){
     unsigned long v=XGetPixel(im,i,j);total+=54*((v>>16)&255)+183*((v>>8)&255)+19*(v&255);n++;}
    XDestroyImage(im);if(n){int l=total/(256*n); if(l>133)white=0;else if(l<108)white=1;}
   }
  }
  if(alpha!=last||white!=old||strcmp(prev,buf)){
   XRenderFillRectangle(d,PictOpSrc,XftDrawPicture(draw),&clear,0,0,W,H);
   XGlyphInfo g; XftTextExtents8(d,f,(FcChar8*)buf,5,&g);
   unsigned short k=alpha*65535/4,b=white?k:0;
   XftColor col={.color={b,b,b,k}};
   XftDrawString8(draw,&col,f,(W-g.width)/2+g.x,(H-g.height)/2+g.y,(FcChar8*)buf,5);
   if(strcmp(prev,buf)){
    XImage*im=XGetImage(d,p,0,0,W,H,AllPlanes,ZPixmap);
    if(im){for(int j=0;j<H;j++)for(int i=0;i<W;i++)skip[j][i]=XGetPixel(im,i,j)>>24;XDestroyImage(im);}
   }
   XCopyArea(d,p,w,gc,0,0,W,H,0,0);XFlush(d);
   last=alpha;old=white;strcpy(prev,buf);
  }
  usleep(alpha>0&&alpha<4?22000:90000);
 }
}
