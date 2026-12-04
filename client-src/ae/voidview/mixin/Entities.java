package ae.voidview.mixin;
import ae.voidview.VoidState;
import net.minecraft.*;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(value=class_898.class,remap=false)
public class Entities {
 @Inject(method="method_3950(Lnet/minecraft/class_1297;Lnet/minecraft/class_4604;DDD)Z",at=@At("HEAD"),cancellable=true,remap=false,require=0)
 private void ae$entities(class_1297 e,class_4604 f,double x,double y,double z,CallbackInfoReturnable<Boolean> ci){if(VoidState.outside(e.method_23317(),e.method_23321()))ci.setReturnValue(false);}
}
