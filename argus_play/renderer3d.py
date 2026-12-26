"""OpenGL 3.3 offscreen 3-D renderer integrated into the existing desktop HUD.

Real depth-tested triangles, perspective, material shaders, shadow maps and
multisampling. No game assets or network services are required.
"""
from collections import OrderedDict
from sys import platform
import numpy as np
from argus_play.mesh3d import look_at,perspective,orthographic
from argus_play.scenes3d import build_scene
from argus_play.scene_motion import dynamic_geometry,camera_pose

VERTEX="""
#version 330
in vec3 in_position;
in vec3 in_normal;
uniform mat4 view_projection;
uniform mat4 light_matrix;
out vec3 world;
out vec3 normal;
out vec4 light_coord;
void main() {
 world=in_position; normal=in_normal;
 light_coord=light_matrix*vec4(world,1.);
 gl_Position=view_projection*vec4(world,1.);
}
"""
FRAGMENT="""
#version 330
in vec3 world; in vec3 normal; in vec4 light_coord;
uniform vec3 base_color;
uniform int pattern;
uniform float roughness;
uniform vec3 eye;
uniform vec3 sun;
uniform int indoor;
uniform sampler2D shadow_map;
out vec4 frag;
float hash(vec3 a){return fract(sin(dot(a,vec3(127.1,311.7,74.7)))*43758.5453);}
float noise(vec3 p){
 vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
 mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);
}
float shadow(vec3 n){
 vec3 p=light_coord.xyz/light_coord.w*.5+.5;
 if(p.z>1.||p.z<0.||p.x<0.||p.x>1.||p.y<0.||p.y>1.)return 1.;
 float bias=max(.00055*(1.-dot(n,sun)),.00022);
 float light=0.;vec2 texel=1./vec2(textureSize(shadow_map,0));
 for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)
  light+=p.z-bias<=texture(shadow_map,p.xy+vec2(x,y)*texel).r?1.:0.;
 return .35+.65*light/9.;
}
void main(){
 vec3 n=normalize(normal),v=normalize(eye-world);
 vec3 c=base_color;float detail=noise(world*18.);
 if(pattern==1){
  float mowing=mod(floor(world.z/2.7),2.0);
  float broad=noise(world*.8),blade=noise(world*47.);
  float aa=clamp(1.-length(fwidth(world))*24.,0.,1.);
  c*=.89+.09*mowing+.16*broad+.075*detail+.08*(blade-.5)*aa;
  n=normalize(n+vec3(noise(world*30.)-.5,0,noise(world*27.+4.)-.5)*.09*aa);
 }else if(pattern==2){
  float board=floor(world.x*8.);
  float grain=noise(vec3(world.x*38.,world.y*8.,world.z*1.7));
  float offset=hash(vec3(board,3,0))*2.7;
  float plank=floor((world.z+offset)/2.7);
  float seam=smoothstep(.006,.035,fract(world.x*8.));
  float endseam=smoothstep(.005,.025,fract((world.z+offset)/2.7));
  c*= (.88+.09*hash(vec3(board,plank,0))+.13*grain)*(.87+.13*min(seam,endseam));
 }else if(pattern==3){c*=.87+.20*detail;}
 else if(pattern==4){c*=.92+.11*detail;}
 else if(pattern==5){c*=.90+.16*noise(world*58.);}
 else if(pattern==6){c*=.76+.34*noise(world*5.)+.17*detail;}
 else if(pattern==8){frag=vec4(min(vec3(1.),base_color*1.13),1.);return;}
 c=pow(max(c,vec3(0.)),vec3(2.2));
 float diffuse=max(dot(n,sun),0.);
 float sh=shadow(n);
 if(indoor==1)sh=mix(.73,1.,sh);
 vec3 halfv=normalize(sun+v);
 float spec=pow(max(dot(n,halfv),0.),mix(110.,8.,roughness))*(1.-roughness)*.36*sh;
 vec3 ambient=indoor==1?vec3(.54,.52,.51):vec3(.41,.48,.56);
 vec3 lit=c*(ambient+vec3(1.,.93,.81)*diffuse*sh*1.05)+spec*vec3(1.,.96,.86);
 if(indoor==1){
   // A repeating overhead area-light approximation, with warm floor reflections.
   float z=2.-round((2.-world.z)/5.)*5.;
   vec3 lamp=vec3(0.,5.3,z)-world;
   vec3 ld=normalize(lamp);
   float attenuation=1./(1.+dot(lamp,lamp)*.045);
   float nd=max(dot(n,ld),0.);
   float reflected=pow(max(dot(n,normalize(ld+v)),0.),mix(96.,10.,roughness));
   lit+=c*vec3(1.,.86,.70)*nd*attenuation*.58+reflected*attenuation*(1.-roughness)*vec3(.43,.38,.31);
 }
 // Atmospheric depth separates distant geometry in outdoor scenes.
 float fog=indoor==1?0.:1.-exp(-length(eye-world)*.004);
 lit=mix(lit,vec3(.34,.50,.62),fog);
 frag=vec4(pow(max(lit,vec3(0.)),vec3(1./2.2)),1.);
}
"""
DEPTH_VERTEX="""
#version 330
in vec3 in_position;
uniform mat4 light_matrix;
void main(){gl_Position=light_matrix*vec4(in_position,1.);}
"""
DEPTH_FRAGMENT="#version 330\nvoid main(){}"
SKY_VERTEX="""
#version 330
out vec2 uv;
void main(){
 vec2 a=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 uv=a;gl_Position=vec4(a*2.-1.,.9999,1.);
}
"""
SKY_FRAGMENT="""
#version 330
in vec2 uv;uniform int indoor;out vec4 frag;
float hash2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453123);}
float noise2(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash2(i),hash2(i+vec2(1,0)),f.x),mix(hash2(i+vec2(0,1)),hash2(i+vec2(1,1)),f.x),f.y);
}
float fbm(vec2 p){
 float s=0.,a=.5;
 for(int i=0;i<5;i++){s+=a*noise2(p);p=p*2.02+vec2(9.,3.);a*=.5;}
 return s;
}
void main(){
 vec3 bottom=indoor==1?vec3(.16,.22,.27):vec3(.72,.84,.88);
 vec3 top=indoor==1?vec3(.05,.09,.14):vec3(.19,.43,.67);
 float t=clamp(uv.y,0.,1.);
 vec3 c=mix(bottom,top,pow(t,.85));
 if(indoor==0){
   vec2 p=uv*vec2(8.,4.);
   float cloud=smoothstep(.48,.70,fbm(p+vec2(4.,2.)))*smoothstep(.32,.65,t);
   c=mix(c,vec3(.91,.94,.95),cloud*.78);
 }
 frag=vec4(c,1.);
}
"""

class OpenGLUnavailable(RuntimeError):
    """The host cannot supply an OpenGL 3.3 context."""

class Renderer:
    def __init__(self,quality="high",backend=None):
        import moderngl as gl
        self.gl=gl;self.quality=quality
        if backend is None and platform.startswith("linux"):backend="egl"
        try:self.ctx=gl.create_standalone_context(require=330,**({"backend":backend} if backend else {}))
        except Exception as exc:raise OpenGLUnavailable(str(exc)) from exc
        self.program=self.ctx.program(vertex_shader=VERTEX,fragment_shader=FRAGMENT)
        self.depth_program=self.ctx.program(vertex_shader=DEPTH_VERTEX,fragment_shader=DEPTH_FRAGMENT)
        self.sky_program=self.ctx.program(vertex_shader=SKY_VERTEX,fragment_shader=SKY_FRAGMENT)
        self.sky=self.ctx.vertex_array(self.sky_program,[])
        size=1536 if quality=="high" else 768
        self.shadow=self.ctx.depth_texture((size,size));self.shadow.compare_func=""
        self.shadow.repeat_x=self.shadow.repeat_y=False
        self.shadow.filter=(gl.NEAREST,gl.NEAREST)
        self.shadow_fbo=self.ctx.framebuffer(depth_attachment=self.shadow)
        self.cache=OrderedDict();self.targets={};self.closed=False

    @property
    def device(self):return self.ctx.info.get("GL_RENDERER","OpenGL")

    def _matrix(self,program,name,m):program[name].write(np.asarray(m,dtype="f4").T.tobytes())
    def _upload(self,batches):
        result=[]
        try:
            for m,v in batches.items():
                buf=self.ctx.buffer(v.tobytes())
                vao=self.ctx.vertex_array(self.program,[(buf,"3f 3f","in_position","in_normal")])
                depth=self.ctx.vertex_array(self.depth_program,[(buf,"3f 12x","in_position")])
                result.append((m,buf,vao,depth))
            return result
        except Exception:
            self._release_batches(result);raise

    @staticmethod
    def _release_batches(batch):
        for _,buf,vao,depth in batch:
            depth.release();vao.release();buf.release()

    def _static(self,scene):
        if scene.sport not in self.cache:self.cache[scene.sport]=self._upload(scene.geometry)
        self.cache.move_to_end(scene.sport)
        while len(self.cache)>3:
            _,old=self.cache.popitem(last=False);self._release_batches(old)
        return self.cache[scene.sport]

    def _target(self,w,h):
        key=w,h
        if key not in self.targets:
            # Only solo and split dimensions are normally used.
            if len(self.targets)>=3:
                old=self.targets.pop(next(iter(self.targets)))
                for obj in old:obj.release()
            tex=self.ctx.texture(key,3);depth=self.ctx.depth_renderbuffer(key)
            fbo=self.ctx.framebuffer([tex],depth)
            samples=min(4,self.ctx.max_samples) if self.quality=="high" else 0
            if samples>=2:
                color_ms=self.ctx.renderbuffer(key,components=3,samples=samples)
                depth_ms=self.ctx.depth_renderbuffer(key,samples=samples)
                ms=self.ctx.framebuffer([color_ms],depth_ms)
                self.targets[key]=(fbo,tex,depth,ms,color_ms,depth_ms)
            else:self.targets[key]=(fbo,tex,depth)
        return self.targets[key]

    def render(self,sport,target,aim,shot,width,height,style="player"):
        # Pygame/SDL may own a different context; activate ours for each frame.
        with self.ctx:
            return self._render(sport,target,aim,shot,width,height,style)

    def _render(self,sport,target,aim,shot,width,height,style):
        w,h=max(32,int(width)),max(32,int(height))
        scene=build_scene(sport)
        static=self._static(scene);dynamic=self._upload(dynamic_geometry(scene,target,aim,shot))
        try:
            all_items=static+dynamic
            eye,focus=camera_pose(scene,shot,style)
            # Expand vertical FOV on narrow split screens to keep the full court in view.
            fov=scene.fov if w/h>=1.65 else min(68,scene.fov+13)
            vp=perspective(fov,w/h)@look_at(eye,focus)
            center=np.array((0,0,-scene.length*.5))
            spread=max(scene.width,scene.length)*.72+5
            light=np.array((-0.48,.84,.32),dtype="f4");light/=np.linalg.norm(light)
            light_eye=center+light*max(35,scene.length*1.8)
            light_matrix=orthographic(-spread,spread,-spread,spread,.1,max(85,scene.length*4))@look_at(light_eye,center)
            self.shadow_fbo.use();self.ctx.viewport=(0,0,*self.shadow.size)
            self.ctx.enable(self.gl.DEPTH_TEST);self.ctx.depth_func="<"
            self.shadow_fbo.clear(depth=1.)
            self._matrix(self.depth_program,"light_matrix",light_matrix)
            for m,_,_,vao in all_items:
                if m.pattern not in (8,9):vao.render(self.gl.TRIANGLES)
            targets=self._target(w,h);fbo=targets[0];draw=targets[3] if len(targets)>3 else fbo
            draw.use();self.ctx.viewport=(0,0,w,h);draw.clear(.08,.13,.18,1.,depth=1.)
            self.ctx.disable(self.gl.DEPTH_TEST)
            self.sky_program["indoor"].value=int(scene.indoor);self.sky.render(self.gl.TRIANGLES,vertices=3)
            self.ctx.enable(self.gl.DEPTH_TEST)
            self._matrix(self.program,"view_projection",vp);self._matrix(self.program,"light_matrix",light_matrix)
            self.program["eye"].value=eye;self.program["sun"].value=tuple(light)
            self.program["indoor"].value=int(scene.indoor)
            self.shadow.use(0);self.program["shadow_map"].value=0
            for m,_,vao,_ in all_items:
                self.program["base_color"].value=m.color
                self.program["pattern"].value=m.pattern
                self.program["roughness"].value=m.roughness
                vao.render(self.gl.TRIANGLES)
            if draw is not fbo:self.ctx.copy_framebuffer(fbo,draw)
            return fbo.read(components=3,alignment=1)
        finally:self._release_batches(dynamic)

    def close(self):
        if self.closed:return
        self.closed=True
        self.ctx.__enter__()
        for v in self.cache.values():self._release_batches(v)
        for v in self.targets.values():
            for obj in v:obj.release()
        for obj in (self.shadow_fbo,self.shadow,self.sky,self.sky_program,self.depth_program,self.program):obj.release()
        self.ctx.release()
