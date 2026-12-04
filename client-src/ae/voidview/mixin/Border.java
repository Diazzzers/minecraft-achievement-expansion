package ae.voidview.mixin;
import ae.voidview.VoidState;
import net.minecraft.*;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(value=class_9978.class,remap=false)
public class Border {
 @Inject(method="method_62322(Lnet/minecraft/class_12078;Lnet/minecraft/class_243;DD)V",at=@At("HEAD"),cancellable=true,remap=false,require=0)
 private void ae$border(class_12078 state,class_243 camera,double a,double b,CallbackInfo ci){if(VoidState.active())ci.cancel();}
}
