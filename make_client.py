from pathlib import Path
import json,subprocess,zipfile
base=Path(__file__).parent; src=base/'client-src'; stubs=base/'compile-stubs'; out=base/'classes'; res=base/'client-resources'
def write(root,name,data):
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(data,encoding='utf-8')
def mc(name,body): write(stubs,'net/minecraft/'+name+'.java','package net.minecraft; public class '+name+' '+body+'\n')
for name in ['class_853','class_2680','class_3610','class_2586','class_898','class_4604','class_9978','class_12078','class_243']:
 mc(name,'{}')
mc('class_2382','{ public int method_10263(){return 0;} public int method_10260(){return 0;} }')
mc('class_2338','extends class_2382 {}')
mc('class_2248','{public class_2680 method_9564(){return null;}}')
mc('class_2246','{public static class_2248 field_10124;}')
mc('class_3611','{public class_3610 method_15785(){return null;}}')
mc('class_3612','{public static class_3611 field_15906;}')
mc('class_2784','{public double method_11976(){return 0;} public double method_11963(){return 0;} public double method_11958(){return 0;} public double method_11977(){return 0;}}')
mc('class_638','{public class_2784 method_8621(){return null;}}')
mc('class_761','{public void method_3279(){}}')
mc('class_310','{public class_638 field_1687;public class_761 field_1769;}')
mc('class_1297','{public double method_23317(){return 0;}public double method_23321(){return 0;}}')
# Signature-only compile stubs are NOT included in the actual mod jar.
for rel,body in {
'org/spongepowered/asm/mixin/Mixin.java':'package org.spongepowered.asm.mixin; import java.lang.annotation.*; @Retention(RetentionPolicy.CLASS) @Target(ElementType.TYPE) public @interface Mixin { Class<?>[] value() default {}; String[] targets() default {}; boolean remap() default true; }',
'org/spongepowered/asm/mixin/injection/At.java':'package org.spongepowered.asm.mixin.injection; import java.lang.annotation.*; @Retention(RetentionPolicy.RUNTIME) public @interface At { String value(); boolean remap() default true; }',
'org/spongepowered/asm/mixin/injection/Inject.java':'package org.spongepowered.asm.mixin.injection; import java.lang.annotation.*; @Retention(RetentionPolicy.RUNTIME) @Target(ElementType.METHOD) public @interface Inject { String[] method(); At[] at(); boolean cancellable() default false; boolean remap() default true; int require() default -1; }',
'org/spongepowered/asm/mixin/injection/callback/CallbackInfo.java':'package org.spongepowered.asm.mixin.injection.callback; public class CallbackInfo {public void cancel(){}}',
'org/spongepowered/asm/mixin/injection/callback/CallbackInfoReturnable.java':'package org.spongepowered.asm.mixin.injection.callback; public class CallbackInfoReturnable<T> extends CallbackInfo {public void setReturnValue(T value){}}',
}.items(): write(stubs,rel,body)
write(src,'ae/voidview/VoidState.java','''package ae.voidview;
import net.minecraft.*;
public final class VoidState {
 public record Bounds(double west,double east,double north,double south) {
   public boolean outside(double x,double z) {return x<west||x>=east||z<north||z>=south;}
 }
 private static volatile Bounds bounds;
 private static class_638 lastWorld;
 public static boolean active(){return bounds!=null;}
 public static boolean outside(double x,double z){Bounds b=bounds;return b!=null&&b.outside(x,z);}
 public static boolean hidden(class_2338 p){return outside(p.method_10263()+0.5,p.method_10260()+0.5);}
 public static void tick(class_310 client){
   class_638 w=client.field_1687;
   Bounds next=null;
   if(w!=null){class_2784 b=w.method_8621(); double west=b.method_11976(),east=b.method_11963(),north=b.method_11958(),south=b.method_11977();
     if(east-west>0 && east-west<100000 && south-north>0 && south-north<100000) next=new Bounds(west,east,north,south);
   }
   boolean changed=!java.util.Objects.equals(bounds,next)||lastWorld!=w;
   lastWorld=w; bounds=next;
   if(changed && w!=null && client.field_1769!=null) client.field_1769.method_3279();
 }
}
''')
header='package ae.voidview.mixin;\nimport ae.voidview.VoidState;\nimport net.minecraft.*;\nimport org.spongepowered.asm.mixin.Mixin;\nimport org.spongepowered.asm.mixin.injection.*;\nimport org.spongepowered.asm.mixin.injection.callback.*;\n'
write(src,'ae/voidview/mixin/ClientTick.java',header+'''@Mixin(value=class_310.class,remap=false)
public class ClientTick {
 @Inject(method="method_1574()V",at=@At("TAIL"),remap=false)
 private void ae$updateBounds(CallbackInfo ci){VoidState.tick((class_310)(Object)this);}
}
''')
write(src,'ae/voidview/mixin/Region.java',header+'''@Mixin(value=class_853.class,remap=false)
public class Region {
 @Inject(method="method_8320(Lnet/minecraft/class_2338;)Lnet/minecraft/class_2680;",at=@At("HEAD"),cancellable=true,remap=false)
 private void ae$blocks(class_2338 p,CallbackInfoReturnable<class_2680> ci){if(VoidState.hidden(p))ci.setReturnValue(class_2246.field_10124.method_9564());}
 @Inject(method="method_8316(Lnet/minecraft/class_2338;)Lnet/minecraft/class_3610;",at=@At("HEAD"),cancellable=true,remap=false)
 private void ae$fluids(class_2338 p,CallbackInfoReturnable<class_3610> ci){if(VoidState.hidden(p))ci.setReturnValue(class_3612.field_15906.method_15785());}
 @Inject(method="method_8321(Lnet/minecraft/class_2338;)Lnet/minecraft/class_2586;",at=@At("HEAD"),cancellable=true,remap=false)
 private void ae$blockEntities(class_2338 p,CallbackInfoReturnable<class_2586> ci){if(VoidState.hidden(p))ci.setReturnValue(null);}
}
''')
write(src,'ae/voidview/mixin/Entities.java',header+'''@Mixin(value=class_898.class,remap=false)
public class Entities {
 @Inject(method="method_3950(Lnet/minecraft/class_1297;Lnet/minecraft/class_4604;DDD)Z",at=@At("HEAD"),cancellable=true,remap=false,require=0)
 private void ae$entities(class_1297 e,class_4604 f,double x,double y,double z,CallbackInfoReturnable<Boolean> ci){if(VoidState.outside(e.method_23317(),e.method_23321()))ci.setReturnValue(false);}
}
''')
write(src,'ae/voidview/mixin/Border.java',header+'''@Mixin(value=class_9978.class,remap=false)
public class Border {
 @Inject(method="method_62322(Lnet/minecraft/class_12078;Lnet/minecraft/class_243;DD)V",at=@At("HEAD"),cancellable=true,remap=false,require=0)
 private void ae$border(class_12078 state,class_243 camera,double a,double b,CallbackInfo ci){if(VoidState.active())ci.cancel();}
}
''')
write(res,'fabric.mod.json',json.dumps({'schemaVersion':1,'id':'ae_voidview','version':'0.2.0-beta','name':'Achievement Expansion: Void View','description':'Client-side visual mask outside a small world border. Never deletes world blocks.','environment':'client','mixins':['ae_voidview.mixins.json'],'depends':{'fabricloader':'>=0.18.0','minecraft':'1.21.11','java':'>=21'},'breaks':{'sodium':'*','iris':'*','optifabric':'*'}},indent=2))
write(res,'ae_voidview.mixins.json',json.dumps({'required':True,'minVersion':'0.8','package':'ae.voidview.mixin','compatibilityLevel':'JAVA_21','client':['ClientTick','Region','Entities','Border'],'injectors':{'defaultRequire':1}},indent=2))
out.mkdir(exist_ok=True)
subprocess.run(['javac','--release','21','-proc:none','-d',str(out),*[str(p) for p in stubs.rglob('*.java')],*[str(p) for p in src.rglob('*.java')]],check=True)
jar=base.parent/'AchievementExpansion-VoidView-1.21.11-beta.jar'
with zipfile.ZipFile(jar,'w',zipfile.ZIP_DEFLATED) as z:
 for p in (out/'ae').rglob('*.class'): z.write(p,p.relative_to(out))
 for p in res.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(res))
print(jar,jar.stat().st_size)
