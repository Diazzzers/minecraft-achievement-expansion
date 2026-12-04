package ae.voidview;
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
