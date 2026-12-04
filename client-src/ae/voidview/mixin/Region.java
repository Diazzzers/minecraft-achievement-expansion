package ae.voidview.mixin;
import ae.voidview.VoidState;
import net.minecraft.*;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(value=class_853.class,remap=false)
public class Region {
 @Inject(method="method_8320(Lnet/minecraft/class_2338;)Lnet/minecraft/class_2680;",at=@At("HEAD"),cancellable=true,remap=false)
 private void ae$blocks(class_2338 p,CallbackInfoReturnable<class_2680> ci){if(VoidState.hidden(p))ci.setReturnValue(class_2246.field_10124.method_9564());}
 @Inject(method="method_8316(Lnet/minecraft/class_2338;)Lnet/minecraft/class_3610;",at=@At("HEAD"),cancellable=true,remap=false)
 private void ae$fluids(class_2338 p,CallbackInfoReturnable<class_3610> ci){if(VoidState.hidden(p))ci.setReturnValue(class_3612.field_15906.method_15785());}
 @Inject(method="method_8321(Lnet/minecraft/class_2338;)Lnet/minecraft/class_2586;",at=@At("HEAD"),cancellable=true,remap=false)
 private void ae$blockEntities(class_2338 p,CallbackInfoReturnable<class_2586> ci){if(VoidState.hidden(p))ci.setReturnValue(null);}
}
